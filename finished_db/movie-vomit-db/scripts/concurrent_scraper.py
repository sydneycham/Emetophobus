#!/usr/bin/env python3
"""
Concurrent movie scraper with checkpointing
Uses asyncio for parallel requests while maintaining respectful delays
"""

import sys
from pathlib import Path
import logging
import asyncio
import json
from datetime import datetime

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / 'src'))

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

# Checkpoint file
CHECKPOINT_FILE = config.PROJECT_ROOT / 'data' / 'scrape_checkpoint.json'


class ConcurrentScraper:
    """Scraper that processes multiple movies in parallel with rate limiting"""
    
    def __init__(self, concurrent_requests=3, delay_between_requests=2.0):
        """
        Initialize concurrent scraper
        
        Args:
            concurrent_requests: Number of parallel requests (default: 3)
            delay_between_requests: Seconds between each request (default: 2.0)
        """
        self.concurrent_requests = concurrent_requests
        self.delay = delay_between_requests
        self.semaphore = asyncio.Semaphore(concurrent_requests)
        
        # Import here to avoid circular imports
        from database import MovieDatabase
        from scraper import MovieScraper
        
        self.db = MovieDatabase(str(config.DATABASE_PATH))
        self.scraper = MovieScraper()
        
        # Stats
        self.success_count = 0
        self.skip_count = 0
        self.not_found_count = 0
        self.fail_count = 0
        
        logger.info(f"ConcurrentScraper initialized: {concurrent_requests} parallel requests, {self.delay}s delay")
    
    async def scrape_one_movie(self, url: str, movie_id: str, current: int, total: int):
        """
        Scrape a single movie with rate limiting
        
        Args:
            url: Movie URL
            movie_id: Movie ID (for logging)
            current: Current index
            total: Total movies to scrape
        """
        async with self.semaphore:
            try:
                # Check if already in database
                if self.db.movie_exists_by_url(url):
                    self.skip_count += 1
                    return
                
                # Scrape the movie (synchronous operation in thread pool)
                loop = asyncio.get_event_loop()
                movie_data = await loop.run_in_executor(None, self.scraper.scrape_movie, url)
                
                if movie_data is None:
                    self.not_found_count += 1
                    if self.not_found_count % 20 == 0:
                        logger.info(f"  [{current}/{total}] Checked {self.not_found_count} empty IDs so far... (found {self.success_count} movies)")
                    return
                
                # Add to database
                added_id = self.db.add_movie(
                    title=movie_data['title'],
                    year=movie_data['year'],
                    url=movie_data['url'],
                    has_vomit=movie_data['has_vomit'],
                    timestamps=movie_data['timestamps'],
                    update_if_exists=True
                )
                
                if added_id:
                    self.success_count += 1
                    vomit_status = "✓ Has vomit" if movie_data['has_vomit'] else "✗ No vomit"
                    logger.info(f"  [{current}/{total}] ID {movie_id}: ✓ {movie_data['title']} ({movie_data['year']}) - {vomit_status}")
                    if movie_data['timestamps']:
                        logger.info(f"    └─ Timestamps: {', '.join(movie_data['timestamps'])}")
                else:
                    self.fail_count += 1
                
                # Respectful delay after each request
                await asyncio.sleep(self.delay)
                
            except Exception as e:
                logger.error(f"  [{current}/{total}] ID {movie_id}: ❌ Error: {e}")
                self.fail_count += 1
    
    async def scrape_batch(self, movie_urls: list, start_index: int = 0):
        """
        Scrape a batch of movies concurrently
        
        Args:
            movie_urls: List of (url, movie_id) tuples
            start_index: Index to start from (for resuming)
        """
        total = len(movie_urls)
        
        # Create tasks for all movies
        tasks = []
        for i, (url, movie_id) in enumerate(movie_urls[start_index:], start=start_index + 1):
            task = self.scrape_one_movie(url, movie_id, i, total)
            tasks.append(task)
        
        # Run all tasks concurrently
        await asyncio.gather(*tasks)
    
    def close(self):
        """Clean up resources"""
        self.scraper.close()
        self.db.close()


def save_checkpoint(start_id: int, end_id: int, last_processed_id: int, stats: dict):
    """Save progress checkpoint"""
    checkpoint = {
        'start_id': start_id,
        'end_id': end_id,
        'last_processed_id': last_processed_id,
        'timestamp': datetime.now().isoformat(),
        'stats': stats
    }
    
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump(checkpoint, f, indent=2)
    
    logger.info(f"💾 Checkpoint saved: processed up to ID {last_processed_id}")


def load_checkpoint():
    """Load checkpoint if exists"""
    if CHECKPOINT_FILE.exists():
        try:
            with open(CHECKPOINT_FILE, 'r') as f:
                checkpoint = json.load(f)
            logger.info(f"📂 Found checkpoint from {checkpoint['timestamp']}")
            logger.info(f"   Last processed ID: {checkpoint['last_processed_id']}")
            return checkpoint
        except Exception as e:
            logger.warning(f"Failed to load checkpoint: {e}")
    return None


async def concurrent_scrape(start_id: int, end_id: int, concurrent_requests: int = 3, 
                           delay: float = 2.0, resume: bool = True):
    """
    Main concurrent scraping function
    
    Args:
        start_id: Starting movie ID
        end_id: Ending movie ID
        concurrent_requests: Number of parallel requests (default: 3)
        delay: Seconds between requests (default: 2.0)
        resume: Whether to resume from checkpoint (default: True)
    """
    logger.info("="*70)
    logger.info(f"CONCURRENT SCRAPER - {concurrent_requests} parallel requests")
    logger.info(f"Scanning movie IDs from {start_id} to {end_id}")
    logger.info(f"Delay: {delay}s between requests (respectful mode)")
    logger.info("="*70)
    
    # Check for checkpoint
    checkpoint = load_checkpoint() if resume else None
    if checkpoint and checkpoint['start_id'] == start_id and checkpoint['end_id'] == end_id:
        resume_from = checkpoint['last_processed_id'] + 1
        logger.info(f"📂 Resuming from ID {resume_from}")
        logger.info(f"   Previous stats: {checkpoint['stats']}")
        user_input = input("\nResume from checkpoint? (y/n): ")
        if user_input.lower() != 'y':
            logger.info("Starting fresh...")
            resume_from = start_id
    else:
        resume_from = start_id
    
    # Generate movie URLs
    movie_urls = []
    for i in range(start_id, end_id + 1):
        url = f"https://www.doesthedogdie.com/media/{i}"
        movie_urls.append((url, str(i)))
    
    # Calculate start index
    start_index = resume_from - start_id
    
    logger.info(f"\n🚀 Starting concurrent scraping...")
    logger.info(f"   IDs to check: {len(movie_urls) - start_index}")
    logger.info(f"   Concurrent requests: {concurrent_requests}")
    logger.info(f"   Estimated time: {((len(movie_urls) - start_index) * delay / concurrent_requests / 60):.1f} minutes")
    logger.info("="*70)
    
    # Create scraper and run
    scraper = ConcurrentScraper(concurrent_requests=concurrent_requests, 
                                delay_between_requests=delay)
    
    try:
        # Save checkpoints every 100 movies
        checkpoint_interval = 100
        remaining_urls = movie_urls[start_index:]
        
        for batch_start in range(0, len(remaining_urls), checkpoint_interval):
            batch_end = min(batch_start + checkpoint_interval, len(remaining_urls))
            batch = remaining_urls[batch_start:batch_end]
            
            # Process batch
            await scraper.scrape_batch([(url, mid) for url, mid in batch], start_index=0)
            
            # Save checkpoint
            last_id = int(batch[-1][1])
            stats = {
                'success': scraper.success_count,
                'skipped': scraper.skip_count,
                'not_found': scraper.not_found_count,
                'failed': scraper.fail_count
            }
            save_checkpoint(start_id, end_id, last_id, stats)
            
            # Progress update
            if batch_end < len(remaining_urls):
                logger.info(f"\n--- Progress: {batch_end}/{len(remaining_urls)} IDs processed ({scraper.success_count} movies found) ---\n")
        
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Interrupted by user")
        # Save final checkpoint
        stats = {
            'success': scraper.success_count,
            'skipped': scraper.skip_count,
            'not_found': scraper.not_found_count,
            'failed': scraper.fail_count
        }
        save_checkpoint(start_id, end_id, resume_from + len(remaining_urls) - 1, stats)
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("CONCURRENT SCRAPING COMPLETE!")
    logger.info("="*70)
    logger.info(f"📊 ID Range: {start_id} to {end_id} ({end_id - start_id + 1} IDs checked)")
    logger.info(f"✓ Valid movies found: {scraper.success_count}")
    logger.info(f"⏭️  Already in database: {scraper.skip_count}")
    logger.info(f"⚠️  Empty IDs (no movie): {scraper.not_found_count}")
    logger.info(f"❌ Errors: {scraper.fail_count}")
    
    total_checked = scraper.success_count + scraper.skip_count + scraper.not_found_count + scraper.fail_count
    if total_checked > 0:
        success_rate = (scraper.success_count / total_checked) * 100
        logger.info(f"📈 Success rate: {success_rate:.1f}% of IDs had valid movies")
    
    # Database stats
    stats = scraper.db.get_stats()
    logger.info(f"\n📚 Total movies in database: {stats['total_movies']}")
    logger.info(f"   Movies with vomit: {stats['movies_with_vomit']}")
    logger.info(f"   Movies without vomit: {stats['movies_without_vomit']}")
    logger.info(f"   Total timestamps: {stats['total_timestamps']}")
    
    # Clean up
    scraper.close()
    
    # Delete checkpoint after successful completion
    if CHECKPOINT_FILE.exists():
        CHECKPOINT_FILE.unlink()
        logger.info("\n✓ Checkpoint cleared (completed successfully)")
    
    logger.info("\n✓ Concurrent scraping complete!")
    logger.info("="*70)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Concurrent movie scraper with checkpointing')
    parser.add_argument('--start-id', type=int, default=1,
                        help='Starting media ID (default: 1)')
    parser.add_argument('--end-id', type=int, default=1000,
                        help='Ending media ID (default: 1000)')
    parser.add_argument('--concurrent', type=int, default=3,
                        help='Number of concurrent requests (default: 3, max: 10)')
    parser.add_argument('--delay', type=float, default=2.0,
                        help='Seconds between requests (default: 2.0)')
    parser.add_argument('--no-resume', action='store_true',
                        help='Start fresh instead of resuming from checkpoint')
    
    args = parser.parse_args()
    
    # Safety check
    if args.concurrent > 10:
        logger.warning("⚠️  Limiting concurrent requests to 10 (you specified {args.concurrent})")
        args.concurrent = 10
    
    if args.delay < 1.0:
        logger.warning("⚠️  Delay less than 1 second is risky! Using 1.0 second minimum.")
        args.delay = 1.0
    
    # Run concurrent scraper
    asyncio.run(concurrent_scrape(
        start_id=args.start_id,
        end_id=args.end_id,
        concurrent_requests=args.concurrent,
        delay=args.delay,
        resume=not args.no_resume
    ))
