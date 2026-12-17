.PHONY: check test build serve new-report
PYTHON ?= python3
BASE_URL ?= https://www.jayden-hansen.com/

check:
	$(PYTHON) scripts/check_content.py

test:
	$(PYTHON) -m unittest discover -s tests -v

build: check test
	hugo --source site --minify --panicOnWarning --cleanDestinationDir --baseURL "$(BASE_URL)"
	$(PYTHON) scripts/check_site.py site/public --base-url "$(BASE_URL)"

serve: check
	hugo server --source site --disableFastRender

new-report:
	@echo 'Use: python3 scripts/new_content.py report --date YYYY-MM-DD --title "Weekly development update" --season 2026 --opponent "Opponent"'
