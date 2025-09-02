from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from .database import Base
from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

Base = declarative_base()

class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)            # 캠페인명 (Meta)
    source = Column(String, index=True)          # 'meta' or 'ga' or 'manual'
    landing_path = Column(String, index=True)    # 예: "/product/abc?utm_source=..."
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class CampaignMetric(Base):
    __tablename__ = "campaign_metrics"
    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    date = Column(Date, index=True)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    pageviews = Column(Integer, default=0)

    campaign = relationship("Campaign", back_populates="metrics")

Campaign.metrics = relationship("CampaignMetric", back_populates="campaign", cascade="all, delete-orphan")

class PageView(Base):
    __tablename__ = "page_views"

    id = Column(Integer, primary_key=True, index=True)
    # user_id = Column(String, index=True)   # === [추가] 사용자 식별자
    page_path = Column(String, index=True)
    # scroll_depth = Column(Integer)         # === [추가] 스크롤 깊이 (예: 25, 50, 75, 100)
    views = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

# ----------------------------
# 캠페인과 페이지 경로 매핑 테이블
class CampaignPageMap(Base):
    __tablename__ = "campaign_page_map"
    id = Column(Integer, primary_key=True, index=True)
    campaign_name = Column(String, index=True)
    page_path = Column(String, index=True)
    start_date = Column(Date)
    end_date = Column(Date)
