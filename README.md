# 🚀 Campaign 통합 대시보드

Google Analytics와 Meta(Facebook) 광고 데이터를 통합하여 캠페인 성과를 분석하는 웹 애플리케이션입니다.

## 📋 프로젝트 개요

이 프로젝트는 마케팅 캠페인의 성과를 종합적으로 분석할 수 있는 대시보드를 제공합니다:

- **Google Analytics 데이터 수집**: 웹사이트 트래픽 및 사용자 행동 분석
- **Meta 광고 데이터 수집**: 페이스북/인스타그램 광고 성과 분석
- **통합 대시보드**: 두 플랫폼의 데이터를 종합하여 캠페인 ROI 분석
- **실시간 모니터링**: 스케줄러를 통한 자동 데이터 수집

## 🏗️ 프로젝트 구조

```
internship/
├── b_end/                    # Backend (FastAPI)
│   ├── api/                  # API 엔드포인트
│   ├── db/                   # 데이터베이스 모델 및 CRUD
│   ├── services/             # 비즈니스 로직
│   ├── scheduler/            # 스케줄링 작업
│   └── main.py              # FastAPI 애플리케이션
├── frontend/                 # Frontend (Next.js)
│   ├── src/                 # 소스 코드
│   ├── public/              # 정적 파일
│   └── package.json         # Node.js 의존성
├── frontend/                 # Next.js 프론트엔드 (선택사항)
├── ai/                      # AI 관련 모듈
├── credentials/             # API 인증 정보
├── data/                    # 데이터 파일들
├── start.sh                 # 서버 시작 스크립트
├── end.sh                   # 서버 종료 스크립트
├── requirements.txt          # Python 의존성
└── README.md               # 프로젝트 문서
```

## 🚀 빠른 시작

### 1. 저장소 클론

```bash
git clone <repository-url>
cd internship
```

### 2. 환경 설정

```bash
# 환경변수 설정 파일 복사
cp env.example .env

# .env 파일을 편집하여 실제 API 키 입력
nano .env
```

필요한 환경변수:
- `GOOGLE_APPLICATION_CREDENTIALS`: Google Analytics 서비스 계정 JSON 파일 경로
- `GA_PROPERTY_ID`: Google Analytics 속성 ID
- `META_AD_ACCOUNT_ID`: Meta 광고 계정 ID
- `META_ACCESS_TOKEN`: Meta 액세스 토큰

### 3. 서버 시작

```bash
# 실행 권한 부여 (최초 1회)
chmod +x start.sh end.sh

# 서버 시작
./start.sh
```

### 4. 접속

- **Backend API**: http://localhost:8000
- **API 문서**: http://localhost:8000/docs
- **Frontend 대시보드**: http://localhost:3000

### 5. 서버 종료

```bash
./end.sh
```

## 🛠️ 수동 설치 및 실행

### Backend 서버

```bash
# 가상환경 생성 및 활성화
python3 -m venv venv
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# Backend 서버 시작
cd b_end
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend 서버

```bash
# Node.js 의존성 설치 (최초 1회)
cd frontend
npm install

# Frontend 서버 시작
npm run dev
```

## 📊 주요 기능

### 1. Google Analytics 데이터 수집
- 웹사이트 트래픽 분석
- 사용자 행동 패턴 분석
- 전환율 및 목표 달성률 추적

### 2. Meta 광고 데이터 수집
- 광고 캠페인 성과 분석
- 비용 대비 수익률(ROAS) 계산
- 타겟팅 효과 분석

### 3. 통합 대시보드
- 실시간 데이터 시각화
- 캠페인별 성과 비교
- ROI 분석 및 리포트 생성

### 4. 자동화
- 스케줄러를 통한 정기 데이터 수집
- 데이터 정제 및 전처리 자동화
- 성과 리포트 자동 생성

## 🔧 기술 스택

### Backend
- **FastAPI**: 고성능 Python 웹 프레임워크
- **SQLAlchemy**: ORM 및 데이터베이스 관리
- **APScheduler**: 작업 스케줄링
- **Google Analytics API**: 웹 분석 데이터 수집
- **Meta Marketing API**: 광고 데이터 수집

### Frontend
- **Next.js**: React 기반 웹 프레임워크
- **TypeScript**: 타입 안전성
- **Tailwind CSS**: 스타일링

### 데이터베이스
- **SQLite**: 개발용 데이터베이스
- **PostgreSQL**: 프로덕션용 데이터베이스 (선택사항)

## 📁 API 엔드포인트

### Health Check
- `GET /health`: 서버 상태 확인

### Google Analytics
- `GET /ga/metrics`: GA 메트릭 데이터 조회
- `POST /ga/collect`: GA 데이터 수집 요청

### Meta
- `GET /meta/campaigns`: 메타 캠페인 데이터 조회
- `POST /meta/collect`: 메타 데이터 수집 요청

## 🔐 인증 및 보안

### Google Analytics
- 서비스 계정 JSON 키 파일 사용
- OAuth 2.0 인증

### Meta
- 액세스 토큰 기반 인증
- 앱 ID 및 앱 시크릿 사용

## 📈 데이터 수집 스케줄

- **Google Analytics**: 매일 오전 9시
- **Meta 광고**: 매일 오전 9시
- **데이터 정제**: 매일 오전 10시
- **리포트 생성**: 매주 월요일 오전 11시

## 🐛 문제 해결

### 일반적인 문제들

1. **포트 충돌**
   ```bash
   # 사용 중인 포트 확인
lsof -i :8000
lsof -i :3000
   
   # 프로세스 종료
   kill -9 <PID>
   ```

2. **가상환경 문제**
   ```bash
   # 가상환경 재생성
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **권한 문제**
   ```bash
   # 스크립트 실행 권한 부여
   chmod +x start.sh end.sh
   ```

### 로그 확인

```bash
# Backend 로그
tail -f b_end/logs/app.log

# Frontend 로그
tail -f frontend/.next/logs/*.log
```

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 📞 지원

프로젝트에 대한 질문이나 문제가 있으시면:

- **이슈 등록**: GitHub Issues 페이지 사용
- **문서**: `/docs` 폴더 참조
- **코드 리뷰**: Pull Request 시 상세한 설명 포함

## 🔄 업데이트 내역

### v1.0.0 (2025-01-XX)
- 초기 버전 릴리즈
- Google Analytics 및 Meta 데이터 수집 기능
- 기본 대시보드 구현
- 자동화 스케줄러 구현

---

**Happy Coding! 🎉**
