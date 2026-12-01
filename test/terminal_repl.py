"""Interactive, top-level-pin cocotb runner for the 298Ap CPU.

Run with ``make terminal`` from this directory. Enter one hexadecimal byte for
each host step. This module is intentionally separate from the automated test
suite so it never waits for terminal input in CI.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles


CLOCK_PERIOD_US = 10
STEP_BIT = 0x40


def value(signal):
    """Return an unsigned integer from a cocotb logic-vector handle."""
    return signal.value.to_unsigned()


def status(dut):
    """Decode the CPU's public PC and OUT-valid fields from `uio_out`."""
    uio = value(dut.uio_out)
    return uio & 0x3F, (uio >> 7) & 1


async def reset(dut):
    """Apply reset long enough for the top-level CPU state to settle."""
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 6)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 5)


async def step(dut, byte):
    """Send one host byte and print the externally visible post-step state."""
    pc_before, _ = status(dut)
    dut.ui_in.value = byte
    dut.uio_in.value = STEP_BIT
    await ClockCycles(dut.clk, 4)
    dut.uio_in.value = 0
    await ClockCycles(dut.clk, 4)
    pc_after, out_valid = status(dut)
    output = value(dut.uo_out)
    print(
        f"step byte=0x{byte:02X}  PC {pc_before:02d}->{pc_after:02d}  "
        f"uo_out=0x{output:02X} ({output:3d})  out_valid={out_valid}",
        flush=True,
    )
    if out_valid:
        print(f"  OUTPUT: 0x{output:02X} ({output})", flush=True)


def show_help():
    """Print the runner's command syntax and a minimal OUT example."""
    print(
        "Enter one hexadecimal byte per step, for example:\n"
        "  60    LDI opcode\n"
        "  2a    LDI operand (ACC = 0x2A)\n"
        "  78    OUT (prints OUTPUT: 0x2A)\n\n"
        "Commands: help, reset, quit\n"
        "Bare numbers are hexadecimal; 0x prefixes are also accepted.",
        flush=True,
    )


@cocotb.test()
async def interactive_cpu(dut):
    """Run the manual terminal loop after starting the simulated clock."""
    cocotb.start_soon(Clock(dut.clk, CLOCK_PERIOD_US, unit="us").start())
    await reset(dut)

    print("298Ap cocotb terminal runner", flush=True)
    print("Reset complete: PC=00, uo_out=0x00, out_valid=0", flush=True)
    show_help()

    while True:
        try:
            command = input("298ap> ").strip().lower()
        except EOFError:
            print("Terminal input closed; stopping simulation.", flush=True)
            return

        if not command:
            continue
        if command in {"quit", "exit", "q"}:
            print("Stopping simulation.", flush=True)
            return
        if command in {"help", "h", "?"}:
            show_help()
            continue
        if command in {"reset", "r"}:
            await reset(dut)
            print("Reset complete: PC=00, uo_out=0x00, out_valid=0", flush=True)
            continue

        try:
            byte = int(command, 16)
        except ValueError:
            print("Enter a hexadecimal byte from 00 to FF, or type help.", flush=True)
            continue
        if not 0 <= byte <= 0xFF:
            print("Byte must be in the range 00 to FF.", flush=True)
            continue
        await step(dut, byte)
