#!/bin/bash

echo "Starting Football AI System with data fetch..."

# Start MCP server
python mcp_servers/apifootball_server.py &
MCP_PID=$!
echo "MCP Server started (PID: $MCP_PID)"

# Wait for MCP server to be ready
sleep 3

# Fetch today's data immediately
echo "Fetching today's matches..."
python fetch_data.py

# Start Celery worker
celery -A app.core.celery worker --loglevel=info &
CELERY_PID=$!
echo "Celery worker started (PID: $CELERY_PID)"

# Start Celery beat (for midnight schedule)
celery -A app.core.celery beat --loglevel=info &
BEAT_PID=$!
echo "Celery beat started (PID: $BEAT_PID)"

echo ""
echo "All services started!"
echo "Data will fetch automatically at midnight and on every restart"
echo ""
echo "To manually fetch data: python fetch_data.py"
echo "To stop all services: pkill -f 'apifootball_server|celery'"