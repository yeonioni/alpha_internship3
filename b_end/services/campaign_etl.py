# b_end/services/campaign_etl.py
import re
import urllib.parse
from datetime import date, datetime, timedelta
from collections import defaultdict

from ..db.database import SessionLocal
from ..db.models import PageView, Campaign, CampaignMetric
# 이미 존재
from .meta_service import get_ad_account_data 
# from b_end.services.ga_service import fetch_ga_pageviews  # optional if you want live GA pull

def parse_utm_campaign_from_path(path: str):
    """URL에서 utm_campaign 파라미터 추출 (없으면 None)"""
    if not path:
        return None
    parsed = urllib.parse.urlparse(path)
    q = urllib.parse.parse_qs(parsed.query)
    return q.get('utm_campaign', [None])[0]

def normalize_path(path: str):
    """쿼리스트링 제거한 path 정규화 (예: /product/1 )"""
    if not path:
        return None
    parsed = urllib.parse.urlparse(path)
    return parsed.path

def upsert_campaign(db, name=None, landing_path=None, source='meta', start_date=None, end_date=None):
    q = db.query(Campaign).filter(Campaign.name==name, Campaign.landing_path==landing_path).first()
    if q:
        # update date range if provided
        changed = False
        if start_date and (not q.start_date or start_date < q.start_date):
            q.start_date = start_date; changed=True
        if end_date and (not q.end_date or end_date > q.end_date):
            q.end_date = end_date; changed=True
        if changed:
            db.add(q); db.commit()
        return q
    c = Campaign(name=name, source=source, landing_path=landing_path, start_date=start_date, end_date=end_date)
    db.add(c); db.commit(); db.refresh(c)
    return c

def aggregate_pageviews_by_campaign(db, start_date=None, end_date=None):
    """
    1) PageView 테이블을 기간별로 읽고 utm_campaign 추출
    2) campaign 테이블에 upsert
    3) campaign_metrics에 날짜별 집계 저장 (upsert)
    """
    if not start_date:
        start_date = date.today() - timedelta(days=7)
    if not end_date:
        end_date = date.today()

    # 가져오기 : PageView는 created_at(타임스탬프)과 page_path 필드 보유
    results = db.query(PageView).filter(
        PageView.created_at >= datetime.combine(start_date, datetime.min.time()),
        PageView.created_at < datetime.combine(end_date + timedelta(days=1), datetime.min.time())
    ).all()

    # accumulate by (campaign_name, date)
    # agg[(campaign, path)][date] = pageviews
    agg = defaultdict(lambda: defaultdict(int)) 
    for pv in results:
        path = pv.page_path
        utm_campaign = parse_utm_campaign_from_path(path)
        normalized = normalize_path(path)
        day = pv.created_at.date()
        # 우선 utm_campaign, 없으면 경로로 fallback
        key_campaign = utm_campaign or normalized 
        agg[(key_campaign, normalized)][day] += pv.views

    # upsert campaigns and metrics
    for (key_campaign, landing_path), day_counts in agg.items():
        # key_campaign may be None if both absent -> skip
        cname = key_campaign or f"unknown:{landing_path}"
        campaign = upsert_campaign(db, name=cname, landing_path=landing_path, source='ga')
        for day, pageviews in day_counts.items():
            # find existing metric
            metric = db.query(CampaignMetric).filter_by(campaign_id=campaign.id, date=day).first()
            if metric:
                metric.pageviews = metric.pageviews + pageviews
            else:
                metric = CampaignMetric(campaign_id=campaign.id, date=day, pageviews=pageviews)
                db.add(metric)
    db.commit()

def fetch_and_write_meta_metrics(db):
    """Meta API에서 impressions/clicks/conversions 가져와 campaigns에 매칭 후 campaign_metrics에 쓰기"""
    # get raw meta insights (assume get_ad_account_data makes request and returns JSON)
    meta_data = get_ad_account_data()
    if not meta_data:
        return
    # meta_data format depends on API; example: {'data': [{'campaign_name': 'X', 'impressions': '100', ...}, ...]}
    for row in meta_data.get('data', []):
        cname = row.get('campaign_name') or row.get('campaign_id')
        impressions = int(row.get('impressions', 0))
        clicks = int(row.get('clicks', 0))
        conversions = int(row.get('conversions', 0))
        # assume row has 'date_start' / 'date_stop' or we assign today
        day = datetime.strptime(row.get('date_start', date.today().isoformat()), "%Y-%m-%d").date()
        # try to find campaign by name
        campaign = db.query(Campaign).filter(Campaign.name==cname).first()
        if not campaign:
            # create campaign with source meta
            campaign = upsert_campaign(db, name=cname, landing_path=None, source='meta')
        metric = db.query(CampaignMetric).filter_by(campaign_id=campaign.id, date=day).first()
        if metric:
            metric.impressions += impressions
            metric.clicks += clicks
            metric.conversions += conversions
        else:
            metric = CampaignMetric(campaign_id=campaign.id, date=day,
                                    impressions=impressions, clicks=clicks, conversions=conversions)
            db.add(metric)
    db.commit()

def run_etl(start_date=None, end_date=None):
    db = SessionLocal()
    try:
        aggregate_pageviews_by_campaign(db, start_date=start_date, end_date=end_date)
        fetch_and_write_meta_metrics(db)
    finally:
        db.close()

if __name__ == "__main__":
    run_etl()
