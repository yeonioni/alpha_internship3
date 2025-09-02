from fastapi import FastAPI
from api.health import router as health_router
from api.ga import router as ga_router # GA 관련 API 라우터 추가
from api.meta import router as meta_router # 메타 API 라우터 추가

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello from root!"}

app.include_router(health_router, prefix="/health")
app.include_router(ga_router, prefix="/ga") # GA 관련 API 라우터 추가
app.include_router(meta_router, prefix="/meta") # 메타 API 라우터 추가
