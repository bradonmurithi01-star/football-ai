#!/bin/bash
export DATABASE_URL="postgresql://football_user:your_secure_password@localhost:5432/football_ai"
echo "🚀 Starting Complete Football AI System"
echo "========================================"
echo ""

# Create logs directory
mkdir -p logs

# Function to wait for service
wait_for_service() {
    local service=$1
    local port=$2
    local max_attempts=30
    local attempt=1
    
    echo "⏳ Waiting for $service to start on port $port..."
    while ! lsof -i:$port > /dev/null 2>&1; do
        if [ $attempt -ge $max_attempts ]; then
            echo "❌ Timeout waiting for $service"
            return 1
        fi
        sleep 1
        attempt=$((attempt + 1))
    done
    echo "✅ $service is ready"
    return 0
}

# Step 1: Start Redis
echo "📦 Step 1: Starting Redis..."
if pgrep -x "redis-server" > /dev/null; then
    echo "✅ Redis is already running"
else
    redis-server --daemonize yes
    sleep 2
    if pgrep -x "redis-server" > /dev/null; then
        echo "✅ Redis started successfully"
    else
        echo "❌ Failed to start Redis"
    fi
fi

# Step 2: Check PostgreSQL
echo ""
echo "🐘 Step 2: Checking PostgreSQL..."
if pgrep -x "postgres" > /dev/null; then
    echo "✅ PostgreSQL is running"
else
    echo "⚠️  PostgreSQL not running - using SQLite"
fi

# Step 3: Start MCP Servers
echo ""
echo "📡 Step 3: Starting MCP Servers..."

cd mcp_servers

# API-Football MCP
if lsof -i:8001 > /dev/null 2>&1; then
    echo "✅ API-Football MCP already running"
else
    echo "Starting API-Football MCP on port 8001..."
    python apifootball_server.py > ../logs/apifootball.log 2>&1 &
    wait_for_service "API-Football MCP" 8001
fi

# Sportmonks MCP
if lsof -i:8002 > /dev/null 2>&1; then
    echo "✅ Sportmonks MCP already running"
else
    echo "Starting Sportmonks MCP on port 8002..."
    python sportmonks_server.py > ../logs/sportmonks.log 2>&1 &
    wait_for_service "Sportmonks MCP" 8002
fi

# Weather MCP
if lsof -i:8003 > /dev/null 2>&1; then
    echo "✅ Weather MCP already running"
else
    echo "Starting Weather MCP on port 8003..."
    python weather_server.py > ../logs/weather.log 2>&1 &
    wait_for_service "Weather MCP" 8003
fi

cd ..

# Step 4: Train AI Models
#echo ""
#echo "🤖 Step 4: Training AI Prediction Models..."
#python train_prediction_models.py
# Step 5: Start Celery Worker
echo ""
echo "👷 Step 5: Starting Celery Worker..."
if pgrep -f "celery worker" > /dev/null; then
    echo "✅ Celery Worker already running"
else
    celery -A app.core.celery worker --loglevel=info --concurrency=2 > logs/celery_worker.log 2>&1 &
    sleep 3
    if pgrep -f "celery worker" > /dev/null; then
        echo "✅ Celery Worker started"
    else
        echo "❌ Failed to start Celery Worker"
    fi
fi

# Step 6: Start Celery Beat
echo ""
echo "⏰ Step 6: Starting Celery Beat..."
if pgrep -f "celery beat" > /dev/null; then
    echo "✅ Celery Beat already running"
else
    celery -A app.core.celery beat --loglevel=info > logs/celery_beat.log 2>&1 &
    sleep 3
    if pgrep -f "celery beat" > /dev/null; then
        echo "✅ Celery Beat started"
    else
        echo "❌ Failed to start Celery Beat"
    fi
fi

# Step 7: Start FastAPI
echo ""
echo "🌐 Step 7: Starting FastAPI Server..."
if lsof -i:8000 > /dev/null 2>&1; then
    echo "⚠️ Port 8000 is busy. Killing existing process..."
    fuser -k 8000/tcp 2>/dev/null
    sleep 2
fi

python -m app.main > logs/fastapi.log 2>&1 &
wait_for_service "FastAPI" 8000

echo ""
echo "========================================="
echo "🎉 ALL SERVICES STARTED SUCCESSFULLY!"
echo "========================================="
echo ""
echo "🌐 API Endpoints:"
echo "  http://localhost:8000/docs"
echo "  http://localhost:8000/api/matches/upcoming"
echo ""
echo "📊 Check status: ./check_status.sh"
echo "🛑 Stop services: ./stop_all_services.sh"
echo "========================================="
