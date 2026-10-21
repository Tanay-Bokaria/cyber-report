#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence

echo "=== Running Python tests & coverage ==="
if python3 -c "import coverage" >/dev/null 2>&1; then
  python3 -m coverage run --source=app -m unittest discover -s tests -v 2>&1 | tee evidence/tests.txt
  python3 -m coverage xml -o evidence/coverage.xml
else
  python3 -m unittest discover -s tests -v 2>&1 | tee evidence/tests.txt
fi

echo "=== Running JavaScript tests & LCOV coverage ==="
if command -v node >/dev/null 2>&1; then
  node --test --experimental-test-coverage --test-reporter=lcov --test-reporter-destination=evidence/lcov.raw tests/test_app_js.test.js || true
  python3 scripts/format_lcov.py
else
  echo "Node.js not available; skipping JS coverage generation"
fi
