from sqlalchemy.orm import Session
from .models import PageView

def create_page_view(db: Session, page_path: str, views: int):
    db_obj = PageView(page_path=page_path, views=views)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def create_pageview(db, pageview):
    db.add(pageview)
    return pageview
