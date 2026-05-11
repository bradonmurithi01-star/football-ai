#!/bin/bash

echo "=== Football AI System Status ==="
echo ""

# Check services
check_port() {
    if lsof -i:$2 > /dev/null 2>&1; then
        echo "✅ $1 (port $2) - RUNNING"
    else
        echo "❌ $1 (port $2) - STOPPED"
    fi
}

check_port "Redis" 6379
check_port "API-Football MCP" 8001
check_port "Sportmonks MCP" 8002
check_port "Weather MCP" 8003
check_port "FastAPI" 8000

echo ""
echo "Background Services:"
if pgrep -f "celery worker" > /dev/null; then
    echo "✅ Celery Worker - RUNNING"
else
    echo "❌ Celery Worker - STOPPED"
fi

if pgrep -f "celery beat" > /dev/null; then
    echo "✅ Celery Beat - RUNNING"
else
    echo "❌ Celery Beat - STOPPED"
fi

echo ""
echo "AI Models:"
if [ -f "xgb_model_cpu.json" ]; then
    echo "✅ XGBoost Model - LOADED"
else
    echo "❌ XGBoost Model - NOT TRAINED"
fi

if [ -f "sgd_model_cpu.pkl" ]; then
    echo "✅ SGD Model - LOADED"
else
    echo "❌ SGD Model - NOT TRAINED"
fi

echo ""
echo "Test API:"
curl -s http://localhost:8000/health 2>/dev/null || echo "⚠️ API not responding"
