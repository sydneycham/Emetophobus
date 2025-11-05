"""
Task scheduler for automated daily scraping
"""
import schedule
import time
import logging
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from automation.daily_scraper import daily_update

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def run_scheduler():
    """Run the scheduler that executes daily updates"""
    logger.info("="*70)
    logger.info("Movie Vomit Database - Scheduler Started")
    logger.info(f"Scheduled time: {config.AUTO_SCRAPE_TIME} daily")
    logger.info("="*70)
    
    # Schedule the daily update
    schedule.every().day.at(config.AUTO_SCRAPE_TIME).do(daily_update)
    
    logger.info(f"Next update scheduled for: {schedule.next_run()}")
    
    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    try:
        run_scheduler()
    except KeyboardInterrupt:
        logger.info("\nScheduler stopped by user")
    except Exception as e:
        logger.error(f"Scheduler error: {e}", exc_info=True)
