#!/bin/bash

echo "正在停止服務..."

# 檢查並停止後端伺服器
if [ -f backend.pid ]; then
    kill $(cat backend.pid)
    rm backend.pid
    echo "後端伺服器已停止。"
else
    echo "找不到後端伺服器的 PID 檔案。"
fi

# 檢查並停止前端伺服器
if [ -f frontend.pid ]; then
    kill $(cat frontend.pid)
    rm frontend.pid
    echo "前端伺服器已停止。"
else
    echo "找不到前端伺服器的 PID 檔案。"
fi

echo "所有服務已關閉。"
