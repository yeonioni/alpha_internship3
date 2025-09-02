'''
import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
AD_ACCOUNT_ID = os.getenv("META_AD_ACCOUNT_ID")

# 로그 설정
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def get_ad_account_data():
    """
    Meta Marketing API에서 광고 계정 데이터 수집
    """
    url = f"https://graph.facebook.com/v19.0/{AD_ACCOUNT_ID}/insights"
    params = {
        "access_token": ACCESS_TOKEN,
        "fields": "impressions,clicks,conversions",
        "date_preset": "today"
    }

    logging.info(f"Requesting Meta API: {url}")
    response = requests.get(url, params=params)
    logging.info(f"Response: {response.status_code} {response.text}")

    if response.status_code == 200:
        return response.json()
    else:
        logging.error(f"Meta API 호출 실패: {response.status_code}")
        return None
'''

import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
AD_ACCOUNT_ID = os.getenv("META_AD_ACCOUNT_ID")

# 로그 설정
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def get_ad_account_data():
    """
    Meta Marketing API에서 광고 계정 데이터 수집
    """
    url = f"https://graph.facebook.com/v19.0/{AD_ACCOUNT_ID}/insights"
    params = {
        "access_token": ACCESS_TOKEN,
        "fields": "impressions,clicks,conversions",
        "date_preset": "today"
    }

    logging.info(f"Requesting Meta API: {url}")
    response = requests.get(url, params=params)
    logging.info(f"Response: {response.status_code} {response.text}")

    if response.status_code == 200:
        return response.json()
    else:
        logging.error(f"Meta API 호출 실패: {response.status_code}")
        return None


def get_meta_data_for_campaign(campaign_name: str, start_date: str, end_date: str):
    """
    특정 캠페인 데이터 조회
    """
    url = f"https://graph.facebook.com/v19.0/{AD_ACCOUNT_ID}/insights"
    params = {
        "access_token": ACCESS_TOKEN,
        "fields": "impressions,clicks,conversions",
        "time_range": {
            "since": start_date,
            "until": end_date
        },
        "filtering": [
            {"field": "campaign.name", "operator": "EQUAL", "value": campaign_name}
        ]
    }

    logging.info(f"Requesting Meta API for campaign '{campaign_name}': {url}")
    response = requests.get(url, params=params)
    logging.info(f"Response: {response.status_code} {response.text}")

    if response.status_code == 200:
        data = response.json().get("data", [])
        if data:
            return {
                "impressions": int(data[0].get("impressions", 0)),
                "clicks": int(data[0].get("clicks", 0)),
                "conversions": int(data[0].get("conversions", 0))
            }
        else:
            return {"impressions": 0, "clicks": 0, "conversions": 0}
    else:
        logging.error(f"Meta API 호출 실패: {response.status_code}")
        return {"impressions": 0, "clicks": 0, "conversions": 0}


# ------------------------------
# 🚀 Mock 버전: 여러 캠페인 데이터 반환
# ------------------------------
def get_meta_data_for_all_campaigns(start_date: str, end_date: str):
    """
    지정된 기간 내 전체 Meta 캠페인 데이터를 실제 API에서 가져옴
    """
    try:
        # 실제 메타 API 호출
        url = f"https://graph.facebook.com/v19.0/{AD_ACCOUNT_ID}/campaigns"
        params = {
            "access_token": ACCESS_TOKEN,
            "fields": "id,name,status,objective",
            "effective_status": "ACTIVE"  # 활성화된 캠페인만
        }

        logging.info(f"Requesting Meta campaigns API: {url}")
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            logging.error(f"Meta campaigns API 호출 실패: {response.status_code}")
            return []

        campaigns_data = response.json().get("data", [])
        
        # 각 캠페인에 대해 insights 데이터 수집
        result = []
        for campaign in campaigns_data:
            campaign_id = campaign.get("id")
            campaign_name = campaign.get("name")
            
            # 캠페인 insights 데이터 조회
            insights_url = f"https://graph.facebook.com/v19.0/{campaign_id}/insights"
            insights_params = {
                "access_token": ACCESS_TOKEN,
                "fields": "impressions,clicks,conversions",
                "time_range": {
                    "since": start_date,
                    "until": end_date
                }
            }
            
            insights_response = requests.get(insights_url, params=insights_params)
            if insights_response.status_code == 200:
                insights_data = insights_response.json().get("data", [])
                if insights_data:
                    insight = insights_data[0]
                    result.append({
                        "campaign_name": campaign_name,
                        "landing_url": f"https://example.com/campaign/{campaign_id}?utm_campaign={campaign_name}&utm_source=meta",
                        "impressions": int(insight.get("impressions", 0)),
                        "clicks": int(insight.get("clicks", 0)),
                    })
                else:
                    # insights 데이터가 없는 경우 기본값
                    result.append({
                        "campaign_name": campaign_name,
                        "landing_url": f"https://example.com/campaign/{campaign_id}?utm_campaign={campaign_name}&utm_source=meta",
                        "impressions": 0,
                        "clicks": 0,
                    })
        
        return result
        
    except Exception as e:
        logging.error(f"메타 API 호출 중 오류 발생: {str(e)}")
        # 오류 발생 시 Mock 데이터 반환 (fallback)
        return [
            {
                "campaign_name": "[2024] 마린패드 MVP1 캠페인",
                "landing_url": "https://example.com/187?utm_campaign=mvp1&utm_source=meta",
                "impressions": 1200,
                "clicks": 300,
            },
            {
                "campaign_name": "[2024] 마린패드 MVP2 캠페인",
                "landing_url": "https://example.com/188?utm_campaign=mvp2&utm_source=meta",
                "impressions": 1500,
                "clicks": 500,
            },
            {
                "campaign_name": "[2024] 마린패드 MVP3 캠페인",
                "landing_url": "https://example.com/189?utm_campaign=mvp3&utm_source=meta",
                "impressions": 1800,
                "clicks": 450,
            },
        ]
