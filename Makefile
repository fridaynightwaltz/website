.PHONY: check
check: build test

.PHONY: serve-build
serve-build:
	python3 -m http.server 8000 --directory _site

.PHONY: build
build: clean-build
	python3 ./scripts/build_pages.py

.PHONY: test
test:
	python3 -m unittest discover -s tests

.PHONY: clean
clean:
	rm -rf ./_site

.PHONY: clean-build
clean-build:
	rm -rf ./_site
