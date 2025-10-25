"""
Check scraping jobs in database
"""
from app.database import SessionLocal
from app import models

db = SessionLocal()

# Get all jobs
jobs = db.query(models.ScrapingJob).order_by(models.ScrapingJob.id.desc()).limit(5).all()

print(f"\n📊 Total jobs: {db.query(models.ScrapingJob).count()}\n")
print("Recent jobs:")
print("-" * 80)

for job in reversed(jobs):
    print(f"ID: {job.id}")
    print(f"Source: {job.source}")
    print(f"Query: {job.query}")
    print(f"Status: {job.status}")
    print(f"Result Count: {job.results_count}")
    print(f"Error: {job.error_message}")
    print(f"Created: {job.created_at}")
    print("-" * 80)

db.close()
