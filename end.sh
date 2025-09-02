#!/bin/bash

# Campaign 통합 대시보드 서버 종료 스크립트
echo "🛑 Campaign 통합 대시보드 서버를 종료합니다..."

# 저장된 프로세스 ID로 종료
if [ -f .backend.pid ]; then
    BACKEND_PID=$(cat .backend.pid)
    echo "🔧 Backend 서버를 종료합니다 (PID: $BACKEND_PID)..."
    kill $BACKEND_PID 2>/dev/null || true
    rm .backend.pid
fi

if [ -f .frontend.pid ]; then
    FRONTEND_PID=$(cat .frontend.pid)
    echo "🎨 Frontend 서버를 종료합니다 (PID: $FRONTEND_PID)..."
    kill $FRONTEND_PID 2>/dev/null || true
    rm .frontend.pid
fi

# 프로세스 이름으로 추가 종료
echo "🔄 남은 프로세스를 정리합니다..."
pkill -f uvicorn 2>/dev/null || true
pkill -f "npm run dev" 2>/dev/null || true

echo "✅ 모든 서버가 종료되었습니다."



