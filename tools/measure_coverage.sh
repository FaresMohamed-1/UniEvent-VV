# usage: bash tools/measure_coverage.sh <report name> <function> <test files...>
# ("--cov=database" would pick the database/ folder, so coverage is run directly.)
PY=.venv/Scripts/python
[ -x "$PY" ] || PY=python
name=$1 function=$2
shift 2
$PY -m coverage run --branch --include=database.py -m pytest -q -p no:cacheprovider "$@" | tail -1
$PY -m coverage json -q -o "evidence/coverage/$name.json"
$PY tools/function_coverage.py "evidence/coverage/$name.json" "$function" | tee "evidence/coverage/$name.txt"
