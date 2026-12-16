#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

IMAGE="${1:?Usage: dast-gate.sh IMAGE REPORT_NAME}"
REPORT="${2:?Report name required}"

[[ "$REPORT" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 1

ZAP_IMAGE="$(cat security/.zap-image)"

RUN_ID="$(date +%s)-$$"
NETWORK="webshield-scan-$RUN_ID"
CONTAINER="webshield-target-$RUN_ID"

mkdir -p reports

cleanup() {
    docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
    docker network rm "$NETWORK" >/dev/null 2>&1 || true
}

trap cleanup EXIT

echo "===== VERIFY TARGET IMAGE ====="

docker image inspect "$IMAGE" >/dev/null

echo "===== ISOLATED SCAN ENVIRONMENT ====="

docker network create --internal "$NETWORK"

docker run -d \
    --name "$CONTAINER" \
    --network "$NETWORK" \
    "$IMAGE"

echo "===== HEALTH CHECK ====="

READY=0

for attempt in $(seq 1 20)
do
    if docker exec "$CONTAINER" \
        wget -qO- http://127.0.0.1/health \
        2>/dev/null | grep -qx healthy
    then
        READY=1
        break
    fi

    sleep 2
done

if [ "$READY" -ne 1 ]; then
    echo "ERROR: Application unavailable"
    exit 1
fi

echo "PASS: Application healthy"

echo "===== REMOVE STALE SCAN REPORTS ====="

rm -f "reports/$REPORT.json" \
      "reports/$REPORT.html"

echo "===== RUN OWASP ZAP ====="

ZAP_EXIT=0

docker run --rm \
    --network "$NETWORK" \
    --memory 1200m \
    --cpus 1.5 \
    --user "$(id -u):$(id -g)" \
    --workdir /zap/wrk \
    --env HOME=/tmp \
    --env JAVA_TOOL_OPTIONS=-Duser.home=/tmp \
    -v "$PWD/reports:/zap/wrk:rw" \
    "$ZAP_IMAGE" \
    zap-baseline.py \
    -t "http://$CONTAINER" \
    -m 1 \
    -r "$REPORT.html" \
    -J "$REPORT.json" \
    -T 5 \
    || ZAP_EXIT=$?

echo "ZAP exit code: $ZAP_EXIT"

case "$ZAP_EXIT" in
    0|1|2) ;;
    *)
        echo "ERROR: Scanner execution failed"
        exit 1
        ;;
esac

test -s "reports/$REPORT.json"
test -s "reports/$REPORT.html"

echo "===== EVALUATE SECURITY POLICY ====="

python3 - "reports/$REPORT.json" "$CONTAINER" "$ZAP_EXIT" <<'PY'
import json
import sys
from collections import Counter
from urllib.parse import urlparse

with open(sys.argv[1]) as f:
    report = json.load(f)

target = sys.argv[2]
zap_exit = int(sys.argv[3])

sites = report.get("site", [])

if not sites:
    print("ERROR: No scanned sites in report")
    sys.exit(1)

matched = [
    site for site in sites
    if urlparse(site.get("@name", "")).hostname == target
]

if not matched:
    print("ERROR: Expected target not found")
    sys.exit(1)

counts = Counter()

for site in matched:
    for alert in site.get("alerts", []):
        risk = int(alert["riskcode"])

        if risk not in (0, 1, 2, 3):
            sys.exit(1)

        counts[risk] += 1
        print(alert["riskdesc"], "-", alert["alert"])

print("High:", counts[3])
print("Medium:", counts[2])
print("Low:", counts[1])
print("Informational:", counts[0])

if counts[3] or counts[2]:
    print("BLOCK: Security policy violation")
    sys.exit(42)

if zap_exit != 0:
    print("BLOCK: Unresolved scanner warnings or failures")
    sys.exit(42)

print("PASS: DAST release gate approved")
PY
