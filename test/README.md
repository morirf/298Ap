![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# CPU tests

The cocotb suite drives the Tiny Tapeout top-level pins, so the same tests can
run against RTL and the gate-level netlist. It covers instruction behavior,
programs, step timing, reset, and a 10,000-step deterministic random program.
See [TEST_PLAN.md](TEST_PLAN.md) for the per-test coverage map, pin-level
protocol, waveform instructions, and terminal-runner examples.

## Run the RTL suite

Install Icarus Verilog and the pinned Python dependencies, then run:

```sh
python -m pip install -r requirements.txt
make -B
```

The GitHub Actions test workflow runs this suite alongside the standalone ALU
and register-file testbenches.

`make -B` writes `results.xml` and `tb.fst`. If GTKWave is installed, inspect
the generated waveform with `gtkwave tb.fst tb.gtkw`.

## Run the terminal runner

Use the interactive cocotb runner to send one instruction or data byte at a
time and see the visible chip state after every step:

```sh
make terminal
```

Enter bytes as hexadecimal. For example, enter `60`, `2a`, then `78` to load
`0x2A` into the accumulator and send it to `uo_out`. The runner reports the
program-counter transition, output value, and `out_valid` after each byte.
Type `help` for commands, `reset` to restart the CPU, and `quit` to stop.
This manual runner is separate from the automated test suite and does not run
in CI.

## Run the gate-level suite

After hardening, put the generated top-level gate netlist at
`test/gate_level_netlist.v`, then run:

```sh
make -B GATES=yes
```

The Tiny Tapeout `gl_test` workflow supplies that netlist and invokes this same
cocotb suite. Local gate-level simulation additionally needs a compatible PDK
and `PDK_ROOT`; see [TEST_PLAN.md](TEST_PLAN.md) for the details.
