#!/usr/bin/env python3
"""
Test script to verify the movie database setup is working
"""

import sys
from pathlib import Path

# Add parent directory to path
parent_dir = Path(__file__).parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / 'src'))

print("="*70)
print("TESTING MOVIE DATABASE SETUP")
print("="*70)

# Test imports
print("\n1. Testing imports...")
try:
    import config
    print("   ✓ config imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import config: {e}")
    sys.exit(1)

try:
    from database import MovieDatabase
    print("   ✓ MovieDatabase imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import MovieDatabase: {e}")
    sys.exit(1)

try:
    from scraper import MovieScraper
    print("   ✓ MovieScraper imported successfully")
except ImportError as e:
    print(f"   ❌ Failed to import MovieScraper: {e}")
    sys.exit(1)

# Test database creation
print("\n2. Testing database creation...")
try:
    db = MovieDatabase(str(config.DATABASE_PATH))
    print(f"   ✓ Database created at: {config.DATABASE_PATH}")
    
    # Test adding a sample movie
    movie_id = db.add_movie(
        title="Test Movie",
        year=2025,
        url="https://www.doesthedogdie.com/media/999999",
        has_vomit=True,
        timestamps=["00:10:00", "00:20:00"]
    )
    print(f"   ✓ Added test movie (ID: {movie_id})")
    
    # Test searching
    results = db.search_movies("Test")
    if results:
        print(f"   ✓ Search working (found {len(results)} result(s))")
    
    # Test stats
    stats = db.get_stats()
    print(f"   ✓ Stats working (Total movies: {stats['total_movies']})")
    
    # Clean up test data
    db.delete_movie(movie_id)
    print(f"   ✓ Deleted test movie")
    
    db.close()
    print("   ✓ Database closed successfully")
    
except Exception as e:
    print(f"   ❌ Database test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test scraper initialization
print("\n3. Testing scraper initialization...")
try:
    scraper = MovieScraper()
    print("   ✓ MovieScraper initialized")
    
    # Test URL generation
    urls = scraper.get_movie_urls_from_range(1, 5)
    print(f"   ✓ URL generation working (generated {len(urls)} URLs)")
    
    scraper.close()
    print("   ✓ Scraper closed successfully")
    
except Exception as e:
    print(f"   ❌ Scraper test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("✅ ALL TESTS PASSED!")
print("="*70)
print("\nYou're ready to run:")
print("  python scripts/setup_database.py")
print("\nOr for a quick test:")
print("  python scripts/setup_database.py --start-id 1 --end-id 10")
print("="*70)
