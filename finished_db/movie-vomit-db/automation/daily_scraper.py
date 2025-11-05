"""
Daily automated scraping script
"""
import logging
import time
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from src.database import MovieDatabase
from src.scraper import MovieScraper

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


def daily_update(max_movies: int = None):
    """Run daily scraping update"""
    max_movies = max_movies or config.MAX_DAILY_MOVIES
    
    logger.info("="*70)
    logger.info(f"Daily Update Started - {datetime.now()}")
    logger.info("="*70)
    
    db = None
    scraper = None
    
    try:
        # Initialize
        db = MovieDatabase(str(config.DATABASE_PATH))
        scraper = MovieScraper(config.SCRAPER_CONFIG)
        
        # Get current stats
        stats_before = db.get_stats()
        logger.info(f"Database stats before update: {stats_before}")
        
        # Get movie URLs
        logger.info(f"Fetching up to {max_movies} movie URLs...")
        movie_urls = scraper.get_movie_urls_from_vomit_page(max_movies)
        
        if not movie_urls:
            logger.warning("No movie URLs found!")
            return
        
        # Scrape movies
        logger.info(f"Scraping {len(movie_urls)} movies...")
        success_count = 0
        fail_count = 0
        skip_count = 0
        
        for i, url in enumerate(movie_urls, 1):
            try:
                # Check if already exists
                db.cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
                if db.cursor.fetchone():
                    skip_count += 1
                    logger.debug(f"[{i}/{len(movie_urls)}] Skipping existing: {url}")
                    continue
                
                # Scrape movie
                logger.info(f"[{i}/{len(movie_urls)}] Scraping: {url}")
                movie_data = scraper.scrape_movie(url)
                
                if movie_data:
                    # Add to database
                    movie_id = db.add_movie(
                        title=movie_data['title'],
                        year=movie_data['year'],
                        url=movie_data['url'],
                        has_vomit=movie_data['has_vomit'],
                        timestamps=movie_data['timestamps'],
                        update_if_exists=True
                    )
                    
                    if movie_id:
                        success_count += 1
                        logger.info(f"  ✓ Added: {movie_data['title']} ({movie_data['year']})")
                    else:
                        fail_count += 1
                else:
                    fail_count += 1
                    logger.warning(f"  ✗ Failed to scrape: {url}")
                
                # Delay between requests
                if i < len(movie_urls):
                    time.sleep(config.SCRAPER_CONFIG['request_delay'])
                    
            except Exception as e:
                logger.error(f"Error processing {url}: {e}")
                fail_count += 1
                continue
        
        # Get stats after update
        stats_after = db.get_stats()
        
        # Summary
        logger.info("="*70)
        logger.info("Daily Update Complete!")
        logger.info("="*70)
        logger.info(f"✓ Successfully scraped: {success_count} movies")
        logger.info(f"⏭️  Skipped (already in DB): {skip_count} movies")
        logger.info(f"✗ Failed: {fail_count} movies")
        logger.info(f"\nDatabase stats after update:")
        logger.info(f"  Total movies: {stats_after['total_movies']} (was {stats_before['total_movies']})")
        logger.info(f"  Movies with vomit: {stats_after['movies_with_vomit']} (was {stats_before['movies_with_vomit']})")
        logger.info(f"  Total timestamps: {stats_after['total_timestamps']} (was {stats_before['total_timestamps']})")
        
    except Exception as e:
        logger.error(f"Daily update failed: {e}", exc_info=True)
    finally:
        if scraper:
            scraper.close()
        if db:
            db.close()
        logger.info(f"Daily Update Finished - {datetime.now()}")


if __name__ == "__main__":
    daily_update()
