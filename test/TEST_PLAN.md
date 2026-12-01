# 298Ap verification guide

This directory verifies the CPU entirely through the Tiny Tapeout top-level
ports. The approach deliberately avoids looking inside the CPU hierarchy, so
the same cocotb suite can exercise both RTL and the post-layout gate-level
netlist.

## Quick commands

Run these from this `test/` directory after activating the Python environment
that contains cocotb:

| Command | Purpose |
| --- | --- |
| `make -B` | Compile and run the top-level RTL cocotb regression. |
| `make test_units` | Run standalone ALU and register-file self-checking benches. |
| `make terminal` | Start the interactive, one-byte-at-a-time cocotb runner. |
| `make -B GATES=yes` | Run the top-level suite against a hardened netlist supplied by the GDS flow. |

The normal regression produces `results.xml` for cocotb and `tb.fst` for
waveform viewing. Open the latter, when GTKWave is installed, with:

```sh
gtkwave tb.fst tb.gtkw
```

`tb.gtkw` is the saved waveform layout. The generated FST and XML files are
simulation outputs, not source artifacts to edit or commit.

## Pin-level test contract

Each simulated host step follows the physical board protocol:

1. Drive an instruction or data byte on `ui_in[7:0]`.
2. Raise the step input, `uio_in[6]`, for at least four clock cycles.
3. Lower it for at least four clock cycles so the CPU can recognize the next
   rising edge.

`test.py` encodes this sequence in `step()`. It observes only the public
outputs: `uo_out[7:0]`, `uio_out[5:0]` (PC), `uio_out[7]` (`out_valid`), and
the direction mask `uio_oe`. The clock period in simulation is 10 microseconds
for easy wave inspection; this is independent of the 50 ns hardware timing
constraint.

## Automated-test inventory

| Test | Main behavior checked |
| --- | --- |
| `test_reset_and_pin_directions` | Reset state and the fixed `uio_oe = 0xBF` direction mask. |
| `test_no_execution_without_step` | Changing `ui_in` alone never executes an instruction. |
| `test_alu_operations` | Register load/store plus XOR, OR, AND, ADD, SUB, shifts, and LOAD. |
| `test_multiply_and_mfhi` | Both bytes of an unsigned multiply result. |
| `test_immediate_widths_and_signed_addi` | Five-bit immediate boundaries and full-byte `LDI`. |
| `test_long_jumps_and_conditions` | Long unconditional, zero, and nonzero jumps. |
| `test_carry_and_16_bit_add_subtract` | Carry/borrow behavior, `ADDC`, `SUBC`, and `LJC`. |
| `test_nested_call_and_return` | Nested `CALL`/`RET` stack sequencing. |
| `test_input_instruction` | The two-step `IN` transaction and held PC. |
| `test_out_valid_repeats_for_same_value` | A new valid pulse even when output data repeats. |
| `test_pc_wraparound` | Six-bit PC rollover after address 63. |
| `test_unused_bytes_are_no_ops` | Every currently unused opcode advances PC while preserving the held output state. |
| `test_fibonacci_at_four_step_speeds` | A short multi-instruction program at four legal pulse widths. |
| `test_10000_random_bytes_against_model` | 10,000 deterministic host steps checked against an architectural Python model. |

The random test uses a fixed seed (`0x298A`), so a failure is repeatable. Its
model tracks architectural state, but comparisons remain limited to values a
host can see: PC, output byte, output-valid pulse, and bidirectional direction
mask.

## Interactive runner

`make terminal` is for manual inspection, not CI. Enter one hexadecimal byte
per prompt. `help`, `reset`, and `quit` are built-in commands.

For a minimal output check, enter:

```text
60
2a
78
```

For an ADD check (`5 + 3 = 8`), enter:

```text
reset
60
05
31
60
03
41
78
```

The runner prints each byte, the PC transition, held output byte, and
`out_valid`; an `OUTPUT:` line marks an `OUT` instruction.

## Gate-level notes

The GDS workflow supplies `gate_level_netlist.v` and the GF180 standard-cell
models. Locally, set `PDK_ROOT` to an installed compatible PDK and place the
netlist at `test/gate_level_netlist.v` before using `GATES=yes`. Do not expect
the gate-level command to work from a plain RTL-only checkout.
