#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence
if python3 -c "import coverage" >/dev/null 2>&1; then
  python3 -m coverage run --source=app -m unittest discover -s tests -v 2>&1 | tee evidence/tests.txt
  python3 -m coverage xml -o evidence/coverage.xml
else
  python3 -m unittest discover -s tests -v 2>&1 | tee evidence/tests.txt
fi
