#!/bin/bash

# 啟動後端 FastAPI 伺服器
echo "正在啟動後端伺服器 (Uvicorn)..."
uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo $BACKEND_PID > backend.pid
echo "後端伺服器已啟動，PID: $BACKEND_PID"

echo "" # 空行

# 啟動前端靜態伺服器
echo "正在啟動前端伺服器 (Serve)..."
serve frontend/ -l 8001 &
FRONTEND_PID=$!
echo $FRONTEND_PID > frontend.pid
echo "前端伺服器已啟動，PID: $FRONTEND_PID"

echo ""
echo "=========================================="
echo "所有服務已啟動！"
echo "後端 API 位於: http://0.0.0.0:8000"
echo "前端網站位於: http://localhost:8001"
echo "若要停止服務，請執行 ./stop_services.sh"
echo "=========================================="
