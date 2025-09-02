from datetime import datetime, timedelta
import os
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import DateRange, Dimension, Metric, RunReportRequest
from ..db.database import SessionLocal
from ..db import crud, models

# 환경 변수 로드
from dotenv import load_dotenv
load_dotenv()

# GA 서비스 계정 키 경로
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CREDENTIALS_PATH = os.path.join(BASE_DIR, "credentials", "ga_service_account.json")

# GA4 Property ID (Google Analytics에서 확인 가능)
GA_PROPERTY_ID = os.getenv("GA_PROPERTY_ID", "352618325") 

def fetch_ga_pageviews():
    """Google Analytics API에서 페이지별 조회수 가져오기"""
    client = BetaAnalyticsDataClient.from_service_account_json(CREDENTIALS_PATH)

    request = RunReportRequest(
        property=f"properties/{GA_PROPERTY_ID}",
        dimensions=[Dimension(name="pagePath")],
        metrics=[Metric(name="screenPageViews")],
        date_ranges=[DateRange(start_date="7daysAgo", end_date="today")],
    )

    response = client.run_report(request)

    data = []
    for row in response.rows:
        page = row.dimension_values[0].value
        views = int(row.metric_values[0].value)
        data.append({"page": page, "views": views})

    return data

def save_to_db(data):
    """수집한 데이터를 DB에 저장"""
    db = SessionLocal()
    try:
        for item in data:
            crud.create_page_view(db, page_path=item["page"], views=item["views"])
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"DB 저장 중 오류 발생: {e}")
    finally:
        db.close()

def run():
    """GA API 호출 후 DB 저장"""
    print("Google Analytics 데이터 수집 시작")
    data = fetch_ga_pageviews()
    print(f"{len(data)}개의 데이터 수집 완료")
    save_to_db(data)
    print("데이터베이스 저장 완료")

if __name__ == "__main__":
    run()
