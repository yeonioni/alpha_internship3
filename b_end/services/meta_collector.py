import os
# import requests
from dotenv import load_dotenv
# from .meta_service import fetch_meta_data
from .meta_service import get_ad_account_data
import logging

load_dotenv()

ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
AD_ACCOUNT_ID = os.getenv("META_AD_ACCOUNT_ID")

# 로그 설정
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def run():
    logging.info("[Meta Collector] 데이터 수집 시작")
    data = get_ad_account_data()
    if data:
        logging.info(f"[Meta Collector] 수집된 데이터: {data}")
        # TODO: DB 저장 로직 추가
    else:
        logging.error("[Meta Collector] 데이터 수집 실패")
    logging.info("[Meta Collector] 작업 종료")

if __name__ == "__main__":
    run()
