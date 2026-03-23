#!/usr/bin/env bash

set -euo pipefail

echo "Quantum-Accelerated API Health Check"
echo "===================================="
echo ""

HEALTH_URL="${API_URL:-http://127.0.0.1:8000}/health"
PREDICT_URL="${API_URL:-http://127.0.0.1:8000}/v1/predict"
API_KEY="${API_KEY:-dev-key-123}"

echo "🔍 Checking health endpoint..."
if HEALTH=$(curl -sS -w "\n%{http_code}" "$HEALTH_URL" 2>/dev/null); then
    HTTP_CODE=$(echo "$HEALTH" | tail -1)
    BODY=$(echo "$HEALTH" | head -1)
    
    if [ "$HTTP_CODE" = "200" ]; then
        echo "✅ Health: $BODY"
    else
        echo "❌ Health endpoint returned $HTTP_CODE"
        exit 1
    fi
else
    echo "❌ Failed to connect to $HEALTH_URL"
    exit 1
fi

echo ""
echo "🔍 Checking predict endpoint (with valid API key)..."
PREDICT_RESPONSE=$(curl -sS -w "\n%{http_code}" -X POST "$PREDICT_URL" \
    -H "Content-Type: application/json" \
    -H "X-API-Key: $API_KEY" \
    -d '{"smiles":"CCO","target_property":"bandgap"}' 2>/dev/null)

PREDICT_CODE=$(echo "$PREDICT_RESPONSE" | tail -1)
PREDICT_BODY=$(echo "$PREDICT_RESPONSE" | head -1)

if [ "$PREDICT_CODE" = "200" ]; then
    echo "✅ Predict (valid key): $PREDICT_CODE OK"
    echo "   Response: $PREDICT_BODY"
else
    echo "❌ Predict endpoint returned $PREDICT_CODE"
    echo "   Response: $PREDICT_BODY"
    exit 1
fi

echo ""
echo "🔍 Checking predict endpoint (with invalid API key)..."
INVALID_RESPONSE=$(curl -sS -w "\n%{http_code}" -X POST "$PREDICT_URL" \
    -H "Content-Type: application/json" \
    -H "X-API-Key: invalid-key" \
    -d '{"smiles":"CCO","target_property":"bandgap"}' 2>/dev/null)

INVALID_CODE=$(echo "$INVALID_RESPONSE" | tail -1)

if [ "$INVALID_CODE" = "401" ]; then
    echo "✅ Predict (invalid key): $INVALID_CODE Unauthorized (as expected)"
else
    echo "❌ Expected 401, got $INVALID_CODE"
    exit 1
fi

echo ""
echo "✅ All health checks passed!"
