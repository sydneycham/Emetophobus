"""
Database setup script with ID range method (no authentication required)
"""

import sys
import argparse
from pathlib import Path
import logging
import time

# Add parent directory to path so we can import config and src modules
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / 'src'))

from database import MovieDatabase
from scraper import MovieScraper
import config

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def setup_database(start_id: int = 1, end_id: int = 1000):
    """
    Initialize database and scrape movies by ID range
    
    Args:
        start_id: Starting media ID (default: 1)
        end_id: Ending media ID (default: 1000)
    """
    logger.info("="*70)
    logger.info(f"Scanning movie IDs from {start_id} to {end_id}")
    logger.info("Only valid movies will be saved to database")
    logger.info("="*70)
    
    # Initialize database
    db = MovieDatabase(str(config.DATABASE_PATH))
    logger.info(f"Database initialized at {config.DATABASE_PATH}")
    
    # Initialize scraper
    scraper = MovieScraper()
    
    logger.info(f"\nGenerating movie URLs from ID range {start_id} to {end_id}")
    logger.info("Note: Not all IDs will have valid movies - this is expected")
    
    # Generate URLs
    movie_urls = scraper.get_movie_urls_from_range(start_id, end_id)
    
    # Scrape movies
    logger.info(f"\nScanning {len(movie_urls)} IDs for valid movies...")
    logger.info(f"Delay between requests: {config.SCRAPER_CONFIG['request_delay']}s")
    logger.info("="*70)
    
    success_count = 0
    skip_count = 0
    not_found_count = 0
    fail_count = 0
    
    for i, url in enumerate(movie_urls, 1):
        try:
            # Extract ID for cleaner logging
            movie_id = url.split('/')[-1]
            
            # Progress indicator every 50 IDs
            if i % 50 == 0:
                logger.info(f"\n--- Progress: {i}/{len(movie_urls)} IDs checked ({success_count} movies found) ---\n")
            
            # Check if already in database
            if db.movie_exists_by_url(url):
                skip_count += 1
                continue
            
            # Scrape the movie
            movie_data = scraper.scrape_movie(url)
            
            if movie_data is None:
                not_found_count += 1
                # Only log every 10th "not found" to reduce noise
                if not_found_count % 10 == 0:
                    logger.info(f"  [{i}/{len(movie_urls)}] Checked {not_found_count} empty IDs so far...")
                continue
            
            # Add to database
            added_id = db.add_movie(
                title=movie_data['title'],
                year=movie_data['year'],
                url=movie_data['url'],
                has_vomit=movie_data['has_vomit'],
                timestamps=movie_data['timestamps'],
                update_if_exists=True
            )
            
            if added_id:
                success_count += 1
                vomit_status = "✓ Has vomit" if movie_data['has_vomit'] else "✗ No vomit"
                logger.info(f"  [{i}/{len(movie_urls)}] ID {movie_id}: ✓ {movie_data['title']} ({movie_data['year']}) - {vomit_status}")
                if movie_data['timestamps']:
                    logger.info(f"    └─ Timestamps: {', '.join(movie_data['timestamps'])}")
            else:
                fail_count += 1
                logger.warning(f"  [{i}/{len(movie_urls)}] ID {movie_id}: ❌ Failed to add to database")
            
            # Be nice to the server
            if i < len(movie_urls):
                time.sleep(config.SCRAPER_CONFIG['request_delay'])
                
        except KeyboardInterrupt:
            logger.info("\n\n⚠️  Interrupted by user")
            break
        except Exception as e:
            logger.error(f"  [{i}/{len(movie_urls)}] ID {url.split('/')[-1]}: ❌ Error: {e}")
            fail_count += 1
            continue
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("SCANNING COMPLETE!")
    logger.info("="*70)
    logger.info(f"📊 ID Range: {start_id} to {end_id} ({end_id - start_id + 1} IDs checked)")
    logger.info(f"✓ Valid movies found: {success_count}")
    logger.info(f"⏭️  Already in database: {skip_count}")
    logger.info(f"⚠️  Empty IDs (no movie): {not_found_count}")
    logger.info(f"❌ Errors: {fail_count}")
    
    total_checked = success_count + skip_count + not_found_count + fail_count
    if total_checked > 0:
        success_rate = (success_count / total_checked) * 100
        logger.info(f"📈 Success rate: {success_rate:.1f}% of IDs had valid movies")
    
    logger.info(f"\n📚 Total movies in database: {success_count + skip_count}")
    
    # Show stats
    stats = db.get_stats()
    logger.info("\n📊 Database Statistics:")
    logger.info(f"  Total movies: {stats['total_movies']}")
    logger.info(f"  Movies with vomit: {stats['movies_with_vomit']}")
    logger.info(f"  Movies without vomit: {stats['movies_without_vomit']}")
    logger.info(f"  Total timestamps: {stats['total_timestamps']}")
    
    # Close connections
    scraper.close()
    db.close()
    
    logger.info("\n✓ Database setup complete!")
    logger.info(f"📁 Database location: {config.DATABASE_PATH}")
    logger.info(f"📝 Logs saved to: {config.LOG_FILE}")
    logger.info("="*70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Setup movie database by scanning ID range')
    parser.add_argument('--start-id', type=int, default=1,
                        help='Starting media ID (default: 1)')
    parser.add_argument('--end-id', type=int, default=1000,
                        help='Ending media ID (default: 1000)')
    
    args = parser.parse_args()
    
    setup_database(start_id=args.start_id, end_id=args.end_id)
