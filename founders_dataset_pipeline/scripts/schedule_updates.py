"""
Scheduler for Live RAG Updates
Runs the update pipeline every 6 hours.
"""
import schedule
import time
import sys
from pathlib import Path
from datetime import datetime

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent))

from run_live_rag_update import run_live_rag_update

def job():
    print(f"\n⏰ Starting scheduled update at {datetime.now()}")
    try:
        # Run the update pipeline
        # We can pass arguments here if needed
        run_live_rag_update(max_articles_per_source=30)
        print(f"✅ Update completed at {datetime.now()}")
    except Exception as e:
        print(f"❌ Update failed: {e}")

if __name__ == "__main__":
    print("="*60)
    print("🕒 RAG Update Scheduler")
    print("="*60)
    print("Configuration: Running every 6 hours")
    
    # Schedule the job
    schedule.every(6).hours.do(job)
    
    # Also run once immediately on startup
    print("🚀 Starting initial update...")
    job()
    
    print("\n💤 Scheduler is running. Press Ctrl+C to stop.")
    
    while True:
        schedule.run_pending()
        time.sleep(60)
