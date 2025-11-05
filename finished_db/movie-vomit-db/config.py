"""
Configuration settings for movie vomit database
"""

from pathlib import Path
import logging

# Project root directory
PROJECT_ROOT = Path(__file__).parent

# Database settings
DATABASE_PATH = PROJECT_ROOT / 'data' / 'movies.db'
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# Logging settings
LOG_FILE = PROJECT_ROOT / 'logs' / 'scraper.log'
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

# Scraper settings
SCRAPER_CONFIG = {
    'base_url': 'https://www.doesthedogdie.com',
    'request_delay': 2,  # Seconds between requests (be respectful!)
    'timeout': 30,  # Request timeout in seconds
    'max_retries': 3,
}

# Timestamp consolidation
TIMESTAMP_TOLERANCE_MINUTES = 3  # Merge timestamps within this many minutes

# Automation settings
AUTO_SCRAPE_ENABLED = True
AUTO_SCRAPE_TIME = '02:00'  # Daily scrape time (24-hour format)
MAX_DAILY_MOVIES = 500  # Maximum movies to scrape per day

# GUI settings
GUI_WINDOW_SIZE = "800x600"
GUI_TITLE = "Movie Vomit Database Search"
