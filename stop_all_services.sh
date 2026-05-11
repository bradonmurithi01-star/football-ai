# stop_all_services.sh
#!/bin/bash

echo "🛑 Stopping All Football AI Services"
echo "===================================="

# Stop FastAPI
echo "Stopping FastAPI..."
fuser -k 8000/tcp 2>/dev/null

# Stop MCP Servers
echo "Stopping MCP Servers..."
fuser -k 8001/tcp 2>/dev/null
fuser -k 8002/tcp 2>/dev/null
fuser -k 8003/tcp 2>/dev/null

# Stop Celery
echo "Stopping Celery workers..."
pkill -f "celery worker"
pkill -f "celery beat"

# Stop Redis (optional - comment if you want to keep Redis running)
echo "Stopping Redis..."
pkill -x "redis-server"

# Stop Python background processes
echo "Stopping Python background services..."
pkill -f "ContinuousLearningService"
pkill -f "PredictionMonitor"

echo ""
echo "✅ All services stopped"
echo ""
echo "To verify: ./check_status.sh"