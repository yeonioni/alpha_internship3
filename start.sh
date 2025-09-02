#!/bin/bash

# Campaign 통합 대시보드 서버 시작 스크립트
echo "🚀 Campaign 통합 대시보드 서버를 시작합니다..."

# 가상환경 생성 및 활성화
if [ ! -d "venv" ]; then
    echo "📦 Python 가상환경을 생성합니다..."
    python3 -m venv venv
fi

echo "🔧 가상환경을 활성화합니다..."
source venv/bin/activate

# 의존성 설치
echo "📚 Python 패키지를 설치합니다..."
pip install -r requirements.txt

# Backend 서버 시작
echo "🔧 Backend 서버를 시작합니다..."
cd b_end
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
echo $! > ../.backend.pid
cd ..

# Frontend 서버 시작 (Next.js)
echo "🎨 Frontend 서버를 시작합니다..."
cd frontend
npm run dev &
echo $! > ../.frontend.pid
cd ..

echo "✅ 모든 서버가 시작되었습니다!"
echo "🌐 Backend API: http://localhost:8000"
echo "🎨 Frontend Dashboard: http://localhost:3000"
echo "📖 API 문서: http://localhost:8000/docs"
echo ""
echo "서버를 종료하려면: ./end.sh"
