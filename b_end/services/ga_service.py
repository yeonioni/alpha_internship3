from dotenv import load_dotenv
load_dotenv()

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, DateRange, Metric, Dimension
from google.oauth2 import service_account
from datetime import date
import os

# 환경 변수에서 서비스 계정 경로와 GA 속성 ID 불러오기
KEY_PATH = os.getenv("GA_CREDENTIAL_PATH")
PROPERTY_ID = os.getenv("GA_PROPERTY_ID")

# 서비스 계정 인증
credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
client = BetaAnalyticsDataClient(credentials=credentials)

def get_page_views(start_date=None, end_date=None):
    """
    Google Analytics 페이지 뷰 데이터 조회
    :param start_date: datetime.date 형식 시작일
    :param end_date: datetime.date 형식 종료일
    :return: RunReportResponse 객체
    """
    # start_date, end_date가 None이면 기본값 적용
    if not start_date:
        start_date = date.today().replace(day=1)  # 이번 달 1일
    if not end_date:
        end_date = date.today()

    # GA API 요청
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        dimensions=[Dimension(name="pagePath")],
        metrics=[Metric(name="screenPageViews")],
        date_ranges=[DateRange(start_date=start_date.isoformat(), end_date=end_date.isoformat())]
    )
    response = client.run_report(request)
    return response
