#include <array>
#include <cinttypes>
#include <cstring>
#include <limits>

#include <vp/itf/io.hpp>
#include <vp/vp.hpp>

#include "mvma_regs.h"

static_assert((RESULT + MVMA_DIM) * sizeof(int32_t) <= MVMA_WINDOW);
static_assert(RESULT_RAM + MVMA_DIM * sizeof(int32_t) <= RAM_SIZE);

class Mvma : public vp::Component
{
public:
    explicit Mvma(vp::ComponentConf &config);
    void reset(bool active) override;

private:
    static vp::IoReqStatus request(vp::Block *block, vp::IoReq *req);
    static void compute_row(vp::Block *block, vp::ClockEvent *event);

    vp::IoSlave input;
    vp::Trace trace;
    vp::ClockEvent compute;
    std::array<int32_t, MVMA_DIM * MVMA_DIM> matrix{};
    std::array<int32_t, MVMA_DIM> vector{};
    std::array<int32_t, MVMA_DIM> result{};
    int32_t status = IDLE;
    unsigned row = 0;
};

Mvma::Mvma(vp::ComponentConf &config)
    : vp::Component(config), compute(this, &Mvma::compute_row)
{
    input.set_req_meth(&Mvma::request);
    new_slave_port("input", &input);
    traces.new_trace("trace", &trace, vp::DEBUG);
}

void Mvma::reset(bool active)
{
    if (active)
    {
        matrix.fill(0);
        vector.fill(0);
        result.fill(0);
        status = IDLE;
        row = 0;
    }
}

vp::IoReqStatus Mvma::request(vp::Block *block, vp::IoReq *req)
{
    auto &self = *static_cast<Mvma *>(block);
    const auto offset = req->get_addr();
    auto *data = req->get_data();
    if (req->get_size() != sizeof(int32_t) || offset % sizeof(int32_t) || !data)
        return vp::IO_REQ_INVALID;

    const auto word = offset / sizeof(int32_t);
    int32_t value;
    if (req->get_is_write())
    {
        if (self.status == BUSY)
            return vp::IO_REQ_INVALID;
        // GVSoC supplies little-endian guest data. The build targets a little-endian host.
        std::memcpy(&value, data, sizeof(value));
        if (word < VECTOR)
        {
            self.matrix[word] = value;
            self.trace.msg("matrix row=%u col=%u value=%" PRId32 "\n",
                           unsigned(word / MVMA_DIM), unsigned(word % MVMA_DIM), value);
        }
        else if (word < COMMAND)
        {
            self.vector[word - VECTOR] = value;
            self.trace.msg("vector index=%u value=%" PRId32 "\n", unsigned(word - VECTOR), value);
        }
        else if (word == COMMAND && value == 1)
        {
            self.row = 0;
            self.status = BUSY;
            self.trace.msg("start\n");
            self.compute.enqueue(MVMA_ROW_CYCLES);
        }
        else
            return vp::IO_REQ_INVALID;
    }
    else
    {
        if (word == STATUS)
        {
            value = self.status;
            self.trace.msg("status value=%" PRId32 "\n", value);
        }
        else if (word >= RESULT && word < RESULT + MVMA_DIM && self.status == DONE)
        {
            value = self.result[word - RESULT];
            self.trace.msg("result index=%u value=%" PRId32 "\n", unsigned(word - RESULT), value);
        }
        else
            return vp::IO_REQ_INVALID;
        std::memcpy(data, &value, sizeof(value));
    }
    return vp::IO_REQ_OK;
}

void Mvma::compute_row(vp::Block *block, vp::ClockEvent *)
{
    auto &self = *static_cast<Mvma *>(block);
    const unsigned row = self.row;
    int64_t sum = 0;
    for (unsigned col = 0; col < MVMA_DIM; ++col)
    {
        const int64_t product = int64_t(self.matrix[row * MVMA_DIM + col]) * self.vector[col];
        if (__builtin_add_overflow(sum, product, &sum))
        {
            self.status = ERROR;
            self.trace.msg("overflow row=%u col=%u\n", row, col);
            return;
        }
        self.trace.msg("mac row=%u col=%u product=%" PRId64 " sum=%" PRId64 "\n",
                       row, col, product, sum);
    }
    if (sum < std::numeric_limits<int32_t>::min() || sum > std::numeric_limits<int32_t>::max())
    {
        self.status = ERROR;
        self.trace.msg("overflow row=%u\n", row);
        return;
    }
    self.result[row] = static_cast<int32_t>(sum);
    self.trace.msg("row index=%u value=%" PRId32 "\n", row, self.result[row]);
    if (++self.row == MVMA_DIM)
    {
        self.status = DONE;
        self.trace.msg("complete\n");
    }
    else
        self.compute.enqueue(MVMA_ROW_CYCLES);
}

extern "C" vp::Component *gv_new(vp::ComponentConf &config)
{
    return new Mvma(config);
}
