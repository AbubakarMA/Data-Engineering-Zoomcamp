from taxi_flow import taxi_ingestion_flow
from prefect.schedules import Cron

if __name__ == "__main__":
    print("📅 Starting scheduler for monthly-taxi-ingestion...")
    print("   Schedule: Midnight on the 1st of every month")
    print("   (Press Ctrl+C to stop the scheduler)")
    
    # FIX: Pass the cron string as a positional argument, not cron="..."
    taxi_ingestion_flow.serve(
        name="monthly-taxi-ingestion",
        schedules=[Cron("0 0 1 * *")], 
        parameters={"month": "2024-01"} 
    )