#!/data/data/com.termux/files/usr/bin/bash

PROJECT="$HOME/smartstudy-ai-pro"
cd "$PROJECT" || exit 1

mkdir -p logs backups

STAMP=$(date +%Y%m%d_%H%M%S)
LOG="logs/automation_$STAMP.log"

exec > >(tee -a "$LOG") 2>&1

echo "=================================="
echo " SMARTSTUDY AI PRO AUTOMATION"
echo "=================================="
echo "Date: $(date)"
echo

echo "[1/4] Checking project structure..."
for folder in backend frontend documentation scripts; do
    if [ -d "$folder" ]; then
        echo "OK: $folder"
    else
        echo "MISSING: $folder"
    fi
done

echo
echo "[2/4] Checking Python dependencies..."
python -c "import fastapi, uvicorn, sqlalchemy, pydantic, pytest; print('Dependencies OK')" || {
    echo "Dependency check failed."
    exit 1
}

echo
echo "[3/4] Running backend tests..."
cd backend || exit 1
python -m pytest -q
TEST_STATUS=$?
cd "$PROJECT" || exit 1

echo
echo "[4/4] Creating project backup..."
if [ "$TEST_STATUS" -eq 0 ]; then
    zip -qr "backups/SmartStudy_$STAMP.zip" . \
        -x "backups/*" "logs/*" "backend/.pytest_cache/*" \
        "backend/**/__pycache__/*" "backend/server.log"
    echo "Backup created successfully."
else
    echo "Tests failed. Backup not created automatically."
fi

echo
if [ "$TEST_STATUS" -eq 0 ]; then
    echo "RESULT: ALL CURRENT BACKEND TESTS PASSED"
else
    echo "RESULT: TESTS FAILED — CHECK LOG"
fi

echo "Log saved: $LOG"
exit "$TEST_STATUS"
