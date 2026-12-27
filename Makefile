ifeq ($(origin BLOOD), undefined)
BLOOD := $(shell command -v blood 2>/dev/null || echo $(HOME)/.blood/bin/blood)
endif
export BLOOD_JOBS ?= 2

.PHONY: help check lint test fuzz verify

help: ## List build, lint, and formal verification targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

check: ## Type-check and capability-check all Blood packages
	$(BLOOD) check

lint: ## Run Blood linter across all packages
	$(BLOOD) lint

test: ## Run unit and pkg/verify property tests
	$(BLOOD) test

fuzz: ## Run VM shrinking fuzz targets
	$(BLOOD) test --fuzz 100 pkg/acoustics

verify: check lint test fuzz ## Run full verification suite
