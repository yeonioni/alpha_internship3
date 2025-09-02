from apscheduler.schedulers.blocking import BlockingScheduler
from .meta_collector import run
from .campaign_etl import run_etl # 캠페인 ETL 함수

def job():
    print("스케줄러 시작 - Meta 데이터 수집")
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
