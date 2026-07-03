DUCK ?= vendor/duck-harness
GAME ?= ft09-0d8bbf25
PASSES ?= 1
MINUTES ?= 10
RUN_NAME ?= smoke

.PHONY: bootstrap smoke official summary

bootstrap:
	python3 scripts/bootstrap_duck.py --path "$(DUCK)"

smoke:
	python3 scripts/local_eval.py --duck "$(DUCK)" --game "$(GAME)" --passes "$(PASSES)" --minutes "$(MINUTES)" --run-name "$(RUN_NAME)"

official:
	python3 scripts/local_eval.py --duck "$(DUCK)" --official --passes "$(PASSES)" --minutes "$(MINUTES)" --run-name "$(RUN_NAME)"

summary:
	python3 scripts/collect_results.py "$(DUCK)/example-run"
