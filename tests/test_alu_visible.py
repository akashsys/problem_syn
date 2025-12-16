import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


@cocotb.test()
async def test_basic_add(dut):
    """
    Visible test:
    - Confirms clock/reset works
    - Confirms ADD opcode path is wired
    """

    clock = Clock(dut.clk, 10, units="ns")
    cocotb.start_soon(clock.start())

    # Reset
    dut.rst_n.value = 0
    dut.alu_pwr_en.value = 1
    dut.iso_en.value = 0
    dut.start.value = 0
    await Timer(20, units="ns")
    dut.rst_n.value = 1

    await RisingEdge(dut.clk)

    # Drive inputs
    dut.A.value = 7
    dut.B.value = 8
    dut.opcode.value = 0x0   # ADD
    dut.start.value = 1

    await RisingEdge(dut.clk)
    dut.start.value = 0

    # Allow result to propagate
    await Timer(40, units="ns")

    assert int(dut.result.value) == 15, "ADD operation failed"


# REQUIRED pytest wrapper
def test_visible_runner():
    import os
    from pathlib import Path
    from cocotb_tools.runner import get_runner

    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent

    sources = [
        proj_path / "sources" / "top_incomplete.v"
    ]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="top",
        always=True,
    )
    runner.test(
        hdl_toplevel="top",
        test_module="tests.test_visible"
    )
