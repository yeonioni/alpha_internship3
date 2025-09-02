from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional
from datetime import datetime
from services.meta_service import get_meta_data_for_all_campaigns, get_meta_data_for_campaign

router = APIRouter()

@router.get("/campaigns")
async def get_campaigns(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    메타 API에서 캠페인 목록을 가져옵니다.
    """
    try:
        campaigns = get_meta_data_for_all_campaigns(start_date, end_date)
        return {"data": campaigns}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"메타 API 호출 중 오류 발생: {str(e)}")

@router.get("/campaign/{campaign_name}")
async def get_campaign_data(
    campaign_name: str,
    start_date: str,
    end_date: str
):
    """
    특정 캠페인의 데이터를 가져옵니다.
    """
    try:
        campaign_data = get_meta_data_for_campaign(campaign_name, start_date, end_date)
        return {"data": campaign_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"캠페인 데이터 조회 중 오류 발생: {str(e)}")
