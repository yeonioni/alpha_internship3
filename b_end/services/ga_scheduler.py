from apscheduler.schedulers.blocking import BlockingScheduler
from .ga_collector import run # GA 데이터 수집 함수
from .campaign_etl import run_etl # 캠페인 ETL 함수

# 로그 설정
import logging
logging.basicConfig(
    filename='ga_scheduler.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def job():
    print("스케줄러 시작 - GA 데이터 수집")
    run()
    print("스케줄러 완료")
    
    run_etl()

if __name__ == "__main__":
    scheduler = BlockingScheduler()
    # 10분마다 실행 예시, 필요하면 조절 가능
    scheduler.add_job(job, 'interval', minutes=10)

    print("스케줄러 실행 중...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("스케줄러 종료")
