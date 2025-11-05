#!/usr/bin/env python3
"""
Re-scrape existing movies in database to fix vomit detection with vote checking
"""

import sys
from pathlib import Path
import logging

# Add parent directory to path
parent_dir = Path(__file__).parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / 'src'))

from database import MovieDatabase
from scraper import MovieScraper
import config
import time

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

def fix_existing_movies():
    """Re-scrape all existing movies to fix vomit detection"""
    
    logger.info("="*70)
    logger.info("RE-SCRAPING EXISTING MOVIES TO FIX VOMIT DETECTION")
    logger.info("="*70)
    
    db = MovieDatabase(str(config.DATABASE_PATH))
    scraper = MovieScraper()
    
    # Get all movies from database
    db.cursor.execute('SELECT id, title, url FROM movies')
    all_movies = db.cursor.fetchall()
    
    total = len(all_movies)
    logger.info(f"\nFound {total} movies in database to re-check")
    logger.info("This will re-scrape each movie with improved vote detection")
    logger.info("="*70)
    
    updated_count = 0
    failed_count = 0
    unchanged_count = 0
    
    for i, (movie_id, title, url) in enumerate(all_movies, 1):
        try:
            logger.info(f"\n[{i}/{total}] Re-scraping: {title}")
            logger.info(f"  URL: {url}")
            
            # Re-scrape the movie
            movie_data = scraper.scrape_movie(url)
            
            if movie_data:
                # Update in database
                db.cursor.execute('''
                    SELECT has_vomit FROM movies WHERE id = ?
                ''', (movie_id,))
                old_has_vomit = db.cursor.fetchone()[0]
                
                # Update movie
                db.cursor.execute('''
                    UPDATE movies 
                    SET has_vomit = ?, date_updated = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (movie_data['has_vomit'], movie_id))
                
                # Update timestamps
                db.cursor.execute('DELETE FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
                if movie_data['timestamps']:
                    for ts in movie_data['timestamps']:
                        db.cursor.execute('''
                            INSERT INTO vomit_timestamps (movie_id, timestamp)
                            VALUES (?, ?)
                        ''', (movie_id, ts))
                
                db.conn.commit()
                
                # Check if it changed
                if old_has_vomit != movie_data['has_vomit']:
                    status_old = "HAS vomit" if old_has_vomit else "NO vomit"
                    status_new = "HAS vomit" if movie_data['has_vomit'] else "NO vomit"
                    logger.info(f"  ✓ UPDATED: {status_old} → {status_new}")
                    updated_count += 1
                else:
                    logger.info(f"  → No change (still: {'HAS vomit' if old_has_vomit else 'NO vomit'})")
                    unchanged_count += 1
                
                if movie_data['timestamps']:
                    logger.info(f"    Timestamps: {', '.join(movie_data['timestamps'])}")
            else:
                logger.warning(f"  ❌ Failed to re-scrape")
                failed_count += 1
            
            # Be nice to the server
            if i < total:
                time.sleep(config.SCRAPER_CONFIG['request_delay'])
                
        except Exception as e:
            logger.error(f"  ❌ Error: {e}")
            failed_count += 1
            continue
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("RE-SCRAPING COMPLETE!")
    logger.info("="*70)
    logger.info(f"✓ Updated (changed): {updated_count} movies")
    logger.info(f"→ Unchanged: {unchanged_count} movies")
    logger.info(f"❌ Failed: {failed_count} movies")
    logger.info(f"📊 Total processed: {total} movies")
    
    # Show new stats
    stats = db.get_stats()
    logger.info("\n📊 Updated Database Statistics:")
    logger.info(f"  Total movies: {stats['total_movies']}")
    logger.info(f"  Movies with vomit: {stats['movies_with_vomit']}")
    logger.info(f"  Movies without vomit: {stats['movies_without_vomit']}")
    logger.info(f"  Total timestamps: {stats['total_timestamps']}")
    
    scraper.close()
    db.close()
    
    logger.info("\n✓ Database fixed!")
    logger.info("="*70)

if __name__ == "__main__":
    fix_existing_movies()
