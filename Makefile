# Reproducible script-only IPK; no host/target cross-compilation required.
.PHONY: all test clean
all:
	python3 build_ipk.py
test:
	python3 tests/test_daemon.py
	python3 tests/test_rpc.py
	python3 tests/test_package.py
clean:
	rm -rf dist
