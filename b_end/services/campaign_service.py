'''
from typing import List, Dict, Optional
from datetime import date, datetime
from .ga_service import get_page_views
from .meta_service import get_meta_data_for_campaign

# 수동 매핑 : GA page_path → 메타 캠페인명
CAMPAIGN_MAPPING = [
    {
        "campaign_name": "[2024] 마린패드 MVP1 캠페인",
        "page_path": "/187",
        "start_date": date(2024, 2, 29),
        "end_date": date(2024, 3, 5),
    },
    {
        "campaign_name": "[2024] 마린패드 MVP2 캠페인",
        "page_path": "/188",
        "start_date": date(2024, 2, 29),
        "end_date": date(2024, 3, 5),
    },
    {
        "campaign_name": "[2024] 마린패드 MVP3 캠페인",
        "page_path": "/189",
        "start_date": date(2024, 2, 29),
        "end_date": date(2024, 3, 5),
    },
]

def get_joined_campaign_data(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> List[Dict]:
    """
    GA 데이터와 Meta 데이터 수동 매핑 기반으로 조합
    날짜 필터링 가능 (start_date, end_date 지정)
    """
    result = []

    # 1. GA 데이터 조회 (필요 시 날짜 필터 적용)
    ga_response = get_page_views(start_date=start_date, end_date=end_date)
    ga_views = [
        {
            "page_path": row.dimension_values[0].value,
            "views": int(row.metric_values[0].value)
        }
        for row in ga_response.rows
    ]

    # 2. 매핑 리스트 순회하며 GA & Meta 데이터 결합
    for mapping in CAMPAIGN_MAPPING:

        # 날짜 필터: 매핑 캠페인 기간이 사용자가 선택한 기간과 겹치는지 확인
        if start_date and mapping["end_date"] < start_date:
            continue
        if end_date and mapping["start_date"] > end_date:
            continue

        # GA 데이터 매핑
        ga_data = next(
            (item for item in ga_views if item["page_path"] == mapping["page_path"]),
            None
        )

        # Meta 캠페인 데이터 (매핑된 기간 사용)
        meta_data = get_meta_data_for_campaign(
            mapping["campaign_name"],
            mapping["start_date"],
            mapping["end_date"]
        )

        # 결과 리스트에 추가
        result.append({
            "date_range": f"{mapping['start_date']}~{mapping['end_date']}",
            "campaign_name": mapping["campaign_name"],
            "page_path": mapping["page_path"],
            "survey_complete": ga_data["views"] if ga_data else 0,
            "impressions": meta_data.get("impressions", 0),
            "clicks": meta_data.get("clicks", 0),
        })

    return result
'''

from typing import List, Dict, Optional
from datetime import date
from urllib.parse import urlparse, parse_qs

from .ga_service import get_page_views
from .meta_service import get_meta_data_for_all_campaigns


def extract_utm_campaign(url: str) -> str:
    """Landing URL에서 utm_campaign 추출"""
    parsed = urlparse(url)
    q = parse_qs(parsed.query)
    return q.get("utm_campaign", [""])[0]


def get_joined_campaign_data(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> List[Dict]:
    """
    GA 데이터와 Meta 데이터를 UTM 파라미터 기반으로 자동 매핑
    날짜 필터링 지원
    """
    result = []

    # 1. GA 데이터 조회
    ga_response = get_page_views(start_date=start_date, end_date=end_date)
    ga_views = [
        {
            "page_path": row.dimension_values[0].value,
            "utm_campaign": row.dimension_values[1].value if len(row.dimension_values) > 1 else "",
            "views": int(row.metric_values[0].value),
        }
        for row in ga_response.rows
    ]

    # 2. Meta 데이터 조회 (여러 캠페인 mock 반환)
    meta_campaigns = get_meta_data_for_all_campaigns(start_date, end_date)

    # Meta → utm_campaign 추출
    meta_processed = []
    for m in meta_campaigns:
        utm_camp = extract_utm_campaign(m.get("landing_url", ""))
        meta_processed.append({
            "campaign_name": m["campaign_name"],
            "landing_url": m.get("landing_url", ""),
            "utm_campaign": utm_camp,
            "impressions": m.get("impressions", 0),
            "clicks": m.get("clicks", 0),
        })

    # 3. Join 수행 (utm_campaign 기준)
    for ga in ga_views:
        meta = next((m for m in meta_processed if m["utm_campaign"] == ga["utm_campaign"]), None)

        result.append({
            "campaign_name": meta["campaign_name"] if meta else "Unmatched",
            "page_path": ga["page_path"],
            "utm_campaign": ga["utm_campaign"],
            "survey_complete": ga["views"],
            "impressions": meta["impressions"] if meta else 0,
            "clicks": meta["clicks"] if meta else 0,
        })

    return result
