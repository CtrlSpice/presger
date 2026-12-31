ifeq ($(origin BLOOD), undefined)
BLOOD := $(shell command -v blood 2>/dev/null || echo $(HOME)/.blood/bin/blood)
endif
export BLOOD_JOBS ?= 2
export BLOOD_TOOLCHAIN ?= 0.0.23
PRESGER_PYTHON ?= $(HOME)/.cache/presger-venv/bin/python3
ifeq ($(origin RENODE), undefined)
RENODE := $(shell command -v renode 2>/dev/null || echo $(HOME)/.local/bin/renode)
endif

.PHONY: help check lint test fuzz compile-fail verify sim-check

help: ## List build, lint, formal verification, and simulation smoke targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-13s %s\n", $$1, $$2}'

check: ## Type-check and capability-check all Blood packages
	$(BLOOD) check

lint: ## Run Blood linter across all packages
	$(BLOOD) lint

test: ## Run unit and pkg/verify property tests
	$(BLOOD) test

fuzz: ## Run VM shrinking fuzz targets
	$(BLOOD) test --fuzz 100 pkg/acoustics
	$(BLOOD) test --fuzz 100 pkg/wav

compile-fail: ## Confirm private struct fields are rejected outside their modules
	BLOOD=$(BLOOD) ./scripts/test-compile-fail.sh

verify: check lint test fuzz compile-fail ## Run full verification suite

sim-check: ## Run optional local RTL, MCU, CAD, and WAV fixture smoke harnesses
	mkdir -p build/sim/rtl build/sim/mcu build/sim/cad
	verilator --cc --exe --build -j 2 --Mdir build/sim/rtl -o Vclamp_q30 sim/rtl/clamp_q30.v sim/rtl/tb_clamp_q30.cpp
	./build/sim/rtl/Vclamp_q30
	yosys -q -s sim/rtl/synth_check.ys
	arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -O2 -Wall -Wextra -Werror -nostdlib -ffreestanding -T sim/mcu/mps2_an505.ld sim/mcu/cortex_m33_smoke.c -o build/sim/mcu/cortex_m33_smoke.elf
	qemu-system-arm -machine mps2-an505 -cpu cortex-m33 -nographic -semihosting-config enable=on,target=native -kernel build/sim/mcu/cortex_m33_smoke.elf
	@if [ -x "$(RENODE)" ]; then "$(RENODE)" --disable-xwt --plain --port -1 -e "include @sim/mcu/renode_smoke.resc"; else echo "SKIP: renode not found at $(RENODE)"; fi
	$(PRESGER_PYTHON) sim/cad/nozzle_collar.py
	sox --i build/sim/cad/reference_tone_24bit_stereo.wav
