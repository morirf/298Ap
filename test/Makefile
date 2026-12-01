# Makefile
# See https://docs.cocotb.org/en/stable/quickstart.html for more info

# Simulator defaults. Override these on the command line if another cocotb
# supported simulator is available.
SIM ?= icarus
FST ?= -fst # Use more efficient FST format
TOPLEVEL_LANG ?= verilog
SRC_DIR = $(CURDIR)/../src
# Keep this list aligned with info.yaml, the list consumed by the GDS flow.
PROJECT_SOURCES = project.v alu.v register_file.v control.v pc.v datapath.v stack.v cpu.v

ifneq ($(GATES),yes)

# RTL simulation compiles the editable source files listed above.
SIM_BUILD				= sim_build/rtl
VERILOG_SOURCES += $(addprefix $(SRC_DIR)/,$(PROJECT_SOURCES))

else

# Gate-level simulation uses the hardened netlist and GF180 cell models. The
# Tiny Tapeout GDS action provides the netlist; local runs need PDK_ROOT.
SIM_BUILD				= sim_build/gl
COMPILE_ARGS    += -DGL_TEST
COMPILE_ARGS    += -DFUNCTIONAL
COMPILE_ARGS    += -DUSE_POWER_PINS
COMPILE_ARGS    += -DSIM
COMPILE_ARGS    += -DUNIT_DELAY=\#1
VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/primitives.v
VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/gf180mcu_fd_sc_mcu7t5v0.v

# this gets copied in by the GDS action workflow
VERILOG_SOURCES += $(CURDIR)/gate_level_netlist.v

endif

# Let Verilog sources include project headers from src/ when needed.
COMPILE_ARGS 		+= -I$(SRC_DIR)

# tb.v wraps the Tiny Tapeout top module for cocotb.
VERILOG_SOURCES += $(CURDIR)/tb.v
TOPLEVEL = tb

# List test modules to run, separated by commas and without the .py suffix.
COCOTB_TEST_MODULES = test

# include cocotb's make rules to take care of the simulator setup
include $(shell cocotb-config --makefiles)/Makefile.sim

# The terminal target selects only the interactive cocotb test. The remaining
# targets are self-checking Verilog unit benches, separate from cocotb.
.PHONY: terminal test_alu test_regfile test_units

terminal:
	$(MAKE) -B COCOTB_TEST_MODULES=terminal_repl COCOTB_TESTCASE=interactive_cpu

test_alu:
	@mkdir -p sim_build
	iverilog -g2012 -Wall -s tb_alu -o sim_build/sim_alu.vvp $(SRC_DIR)/alu.v $(CURDIR)/tb_alu.v
	vvp sim_build/sim_alu.vvp

test_regfile:
	@mkdir -p sim_build
	iverilog -g2012 -Wall -s tb_regfile -o sim_build/sim_regfile.vvp $(SRC_DIR)/register_file.v $(CURDIR)/tb_regfile.v
	vvp sim_build/sim_regfile.vvp

test_units: test_alu test_regfile

