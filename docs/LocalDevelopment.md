# Local development guide

This guide explains the pieces involved in editing and testing 298Ap on a Mac.
The goal is to make the commands predictable rather than something to paste
without context.

## The five things to keep separate

| Thing | What it contains | Where it should live | Keep it? |
| --- | --- | --- | --- |
| Repository | RTL, tests, documentation, and Git history | One stable folder you own | Yes |
| Current directory | The folder your Terminal is operating in right now | Shown by `pwd` | Changes with `cd` |
| Virtual environment | A private Python and package set for this project | `<repo-path>/.venv` | Yes; recreate if broken |
| Simulator | Icarus Verilog commands: `iverilog` and `vvp` | Installed outside the repository | Yes |
| Simulation outputs | FST waveforms, compiled simulation, XML results | `test/` during a run | No; Git ignores them |

The repository is the source of truth. Do not try to maintain two edited
copies. In particular, `/tmp/298Ap-cocotb*` is a temporary convenience copy:
macOS may clear `/tmp`, and it does not automatically receive later edits made
to the real repository.

## Essential terminal ideas

Terminal commands act on the *current directory*. Check it with:

```sh
pwd
```

List the files in that directory with:

```sh
ls
```

Move into the project with `cd`. Replace `<repo-path>` with the actual folder
that contains `src`, `test`, and `info.yaml`:

```sh
cd "<repo-path>"
```

For example, after `cd` succeeds, this should list the project’s main folders:

```sh
ls
# Expected to include: docs  info.yaml  src  test
```

Use quotes around a path when any folder name contains a space. Do not type the
`%` or `$` prompt shown by Terminal; type only the command after it.

## Choose a stable repository location

The Codex workspace path can be convenient, but macOS privacy controls may
restrict Terminal access to `Documents`, `Desktop`, or `Downloads`. A stable
personal development folder such as `/Users/<your-user>/Developer/298Ap` is
usually easier to work with than a dated workspace or `/tmp`.

If Terminal reports `Operation not permitted` while reading or writing the
project, first run `pwd` to confirm the path. Then grant the Terminal app
access in **System Settings → Privacy & Security** (under **Files and Folders**
or **Full Disk Access**, depending on the macOS version). Quit and reopen
Terminal after changing that permission.

Once Terminal can access the original project, copy it to a stable location
only once, then work in that copy:

```sh
mkdir -p /Users/<your-user>/Developer
ditto "<original-repo-path>" /Users/<your-user>/Developer/298Ap
cd /Users/<your-user>/Developer/298Ap
```

Alternatively, clone the repository there with Git if you have its remote URL.
Avoid copying the source into `/tmp` for normal development.

## Python and the virtual environment

`python3` is the system-provided Python command. A *virtual environment*
creates a project-local Python package directory so cocotb and pytest do not
need to be installed globally.

Create it once from the repository root:

```sh
cd "<repo-path>"
python3 -m venv .venv
```

Activate it at the beginning of every new Terminal session:

```sh
source .venv/bin/activate
```

Your prompt should now begin with `(.venv)`. At this point, `python` refers to
the virtual-environment Python, and `cocotb-config` becomes available after
installation:

```sh
python -m pip install --upgrade pip
python -m pip install --no-cache-dir -r test/requirements.txt
which python
which cocotb-config
```

The final two commands should point inside `<repo-path>/.venv/bin/`.

When finished, leave the environment with:

```sh
deactivate
```

### Why the earlier Python errors happened

| Message | Meaning | Fix |
| --- | --- | --- |
| `source: no such file or directory .../bin/activate` | The environment was never created, the path is wrong, or `/tmp` was cleared. | Create `.venv` in the repository, then activate it. |
| `zsh: command not found: python` | The virtual environment is not active. | Use `python3`, or activate `.venv` first. |
| `cocotb-config: Command not found` | Cocotb is not installed in the active environment. | Activate `.venv`, then install `test/requirements.txt`. |
| Missing `*.dist-info/METADATA` | A previous pip installation was interrupted and that environment is incomplete. | Recreate the virtual environment; source files are unaffected. |
| `Operation not permitted` | Usually macOS folder privacy, not a cocotb failure. | Check `pwd` and grant Terminal the needed folder access. |

If the environment itself is incomplete, recreate only that disposable folder
from the repository root:

```sh
python3 -m venv --clear .venv
source .venv/bin/activate
python -m pip install --no-cache-dir -r test/requirements.txt
```

`--clear` affects `.venv` only; it does not remove source code, tests, or Git
history.

## Icarus Verilog

Icarus is the Verilog simulator. The test commands require both `iverilog`
(compiler) and `vvp` (simulation runtime):

```sh
command -v iverilog
command -v vvp
```

On this Apple Silicon Mac, Homebrew commonly installs them under
`/opt/homebrew/bin`. If they are installed but not found in a freshly opened
Terminal, add that directory to the current session’s command path:

```sh
export PATH="/opt/homebrew/bin:$PATH"
```

This affects only the current Terminal window. Add it to your shell setup later
only after the command works normally.

## Daily edit-and-test workflow

Start every session with these commands:

```sh
cd "<repo-path>"
source .venv/bin/activate
git status
```

Edit according to the kind of change:

| Directory/file | Use it for |
| --- | --- |
| `src/` | CPU Verilog RTL. |
| `test/test.py` | Pin-level cocotb regression. |
| `test/terminal_repl.py` | Manual, interactive cocotb test runner. |
| `test/tb_alu.v`, `test/tb_regfile.v` | Standalone Verilog unit benches. |
| `test/TEST_PLAN.md` | Test coverage and workflow documentation. |
| `docs/` | Datasheet, ISA, and local-development documentation. |
| `info.yaml` | Tiny Tapeout project metadata and RTL source list. |

After an RTL or test change, run:

```sh
make -B -C test
make -C test test_units
git diff
```

`make -B -C test` runs the 14 top-level cocotb tests. `test_units` runs the
ALU and register-file benches. `git diff` lets you review exactly what changed
before committing.

## Manual terminal testing

The terminal runner uses the same top-level pin protocol as the automated
suite, but lets you type bytes one at a time:

```sh
cd "<repo-path>"
source .venv/bin/activate
make -C test terminal
```

Type one hexadecimal byte per prompt. For example, this loads and outputs
`0x2A`:

```text
60
2a
78
```

Type `help` for commands, `reset` to restart the CPU, and `quit` to end the
simulator. See [../test/TEST_PLAN.md](../test/TEST_PLAN.md) for more examples.

## Waveforms and generated files

A normal cocotb run writes these files under `test/`:

| File/directory | Purpose |
| --- | --- |
| `tb.fst` | Compact waveform database. |
| `tb.gtkw` | Saved GTKWave signal layout tracked in the repository. |
| `results.xml` | Cocotb test report. |
| `sim_build/` | Compiled simulator output. |

From `test/`, open a waveform with:

```sh
gtkwave tb.fst tb.gtkw
```

Only `tb.gtkw` is source-controlled. The other files are generated and listed
in `.gitignore`.

## RTL simulation versus gate-level simulation

The usual command runs **RTL simulation**: it compiles the editable Verilog in
`src/` and is the correct loop while developing.

**Gate-level simulation** runs after the Tiny Tapeout hardening flow has made a
netlist. It requires `test/gate_level_netlist.v`, GF180 standard-cell models,
and a valid `PDK_ROOT`. It is useful for checking the hardened design but is
not required for normal edits:

```sh
make -B -C test GATES=yes
```

The CI/GDS workflow supplies those gate-level inputs. Do not treat a local
gate-level setup error as an RTL failure.

## Before you commit

```sh
git status
git diff --check
make -B -C test
make -C test test_units
```

`git status` shows untracked files as well as edits. If a new source or test
file belongs in the project, remember to add it when you make your commit.
