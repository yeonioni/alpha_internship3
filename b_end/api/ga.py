from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..services.ga_service import get_page_views
from ..db import crud, database
from ..db.database import get_db
from ..db.models import PageView
from ..db.crud import create_page_view

router = APIRouter()

# DB 세션 의존성
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 1. 조회 전용 API
@router.get("/")
def ga_data():
    try:
        response = get_page_views()

        results = []
        for row in response.rows:
            path = row.dimension_values[0].value
            views = int(row.metric_values[0].value)
            results.append({"page": path, "views": views})

        return results

    except Exception as e:
        return {"error": str(e)}

# 2. 저장 API (DB에 저장)
@router.get("/save")
def save_ga_data(db: Session = Depends(get_db)):
    try:
        response = get_page_views()

        for row in response.rows:
            path = row.dimension_values[0].value
            views = int(row.metric_values[0].value)

            # DB 저장
            crud.create_page_view(db, page_path=path, views=views)

        return {"message": "GA data saved to database."}

    except Exception as e:
        return {"error": str(e)}

@router.get("/db")
def get_saved_ga_data(db: Session = Depends(get_db)):
    data = db.query(PageView).order_by(PageView.created_at.desc()).all()
    return [{"page": row.page_path, "views": row.views, "created_at": row.created_at} for row in data]
