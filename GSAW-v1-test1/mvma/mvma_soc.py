"""RV64 CPU and MMIO matrix-vector accelerator on a shared router."""
from pathlib import Path
import re

from cpu.iss.riscv import Riscv
from gvrun.parameter import TargetParameter
from gvsoc.runner import Target as GvsocTarget
from gvsoc.systree import Component, SlaveItf
from interco.router import Router
from memory.memory import Memory
from utils.loader.loader import ElfLoader
from vp.clock_domain import Clock_domain


# Keep the firmware and model on the same physical address map.
def address_map():
    header = Path(__file__).with_name("mvma_regs.h").read_text()
    return {name: int(value, 16)
            for name, value in re.findall(r"^#define (\w+) (0x[0-9a-f]+)$", header, re.M)}


class MvmaSoc(Component):
    def __init__(self, parent, name=None):
        super().__init__(parent, name)
        binary = TargetParameter(self, name="binary", value=None,
                                 description="Bare-metal ELF to boot").get_value()
        addresses = address_map()
        cpu = Riscv(self, "cpu", isa="rv64im", binaries=[binary] if binary else [])
        bus = Router(self, "bus")
        ram = Memory(self, "ram", size=addresses["RAM_SIZE"])
        mvma = Component(self, "mvma")
        mvma.add_sources(["mvma.cpp"])
        loader = ElfLoader(self, "loader", binary=binary)
        clock = Clock_domain(self, "clock", frequency=100_000_000)

        for component in (cpu, bus, ram, mvma, loader):
            clock.o_CLOCK(component.i_CLOCK())
        bus.o_MAP(ram.i_INPUT(), "ram", base=0, size=addresses["RAM_SIZE"], rm_base=True)
        bus.o_MAP(SlaveItf(mvma, "input", signature="io"), "mvma",
                  base=addresses["MVMA_BASE"], size=addresses["MVMA_WINDOW"], rm_base=True)
        cpu.o_FETCH(bus.i_INPUT())
        cpu.o_DATA(bus.i_INPUT())
        cpu.o_DATA_DEBUG(bus.i_INPUT())
        loader.o_OUT(bus.i_INPUT())
        loader.o_START(cpu.i_FETCHEN())
        loader.o_ENTRY(cpu.i_ENTRY())


class Target(GvsocTarget):
    name = "mvma"
    description = "RV64 with a 128x128 matrix-vector multiplication accelerator"
    model = MvmaSoc
