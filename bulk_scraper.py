import httpx
from bs4 import BeautifulSoup
from movie_scraper import MovieDatabase, DoesTheDogDieScraper
import time
import re
import os

def get_movie_urls_from_vomit_page(max_movies=100):
    """
    Scrape movie URLs from the vomit trigger page
    """
    client = httpx.Client(
        http2=True,
        follow_redirects=True,
        headers={
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
    )
    
    movie_urls = []
    
    try:
        response = client.get("https://www.doesthedogdie.com/does-someone-vomit")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all links to movies (adjust selector based on actual HTML)
        # Looking for links that contain '/media/' in them
        links = soup.find_all('a', href=re.compile(r'/media/\d+'))
        
        for link in links[:max_movies]:
            href = link.get('href')
            if href and '/media/' in href:
                full_url = f"https://www.doesthedogdie.com{href}" if href.startswith('/') else href
                if full_url not in movie_urls:
                    movie_urls.append(full_url)
        
    except Exception as e:
        print(f"Error fetching movie list: {e}")
    finally:
        client.close()
    
    return movie_urls

def bulk_scrape_movies(max_movies=100, delay=2):
    """
    Scrape multiple movies and add them to the database
    
    Args:
        max_movies: Maximum number of movies to scrape
        delay: Seconds to wait between requests (be nice to the server!)
    """
    print("="*70)
    print(f"BULK MOVIE SCRAPER - Scraping up to {max_movies} movies")
    print("="*70)
    
    # Initialize
    db = MovieDatabase('movies.db')
    scraper = DoesTheDogDieScraper()
    
    # Get list of movie URLs
    print("\n[1/3] Fetching list of movies with vomit triggers...")
    movie_urls = get_movie_urls_from_vomit_page(max_movies)
    
    if not movie_urls:
        print("❌ Could not find any movie URLs!")
        return
    
    print(f"✓ Found {len(movie_urls)} movie URLs to scrape")
    
    # Scrape each movie
    print(f"\n[2/3] Scraping movie data (with {delay}s delay between requests)...")
    
    success_count = 0
    fail_count = 0
    skip_count = 0
    
    for i, url in enumerate(movie_urls, 1):
        try:
            print(f"\n[{i}/{len(movie_urls)}] Scraping: {url}")
            
            # Check if already in database
            db.cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
            if db.cursor.fetchone():
                print(f"  ⏭️  Already in database, skipping...")
                skip_count += 1
                continue
            
            # Scrape the movie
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
                    print(f"  ✓ Successfully added: {movie_data['title']} ({movie_data['year']})")
                    if movie_data['timestamps']:
                        print(f"    Timestamps: {', '.join(movie_data['timestamps'])}")
                else:
                    fail_count += 1
            else:
                print(f"  ❌ Failed to scrape movie data")
                fail_count += 1
            
            # Be nice to the server - add delay between requests
            if i < len(movie_urls):
                time.sleep(delay)
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
            fail_count += 1
            continue
    
    # Summary
    print("\n" + "="*70)
    print("SCRAPING COMPLETE!")
    print("="*70)
    print(f"✓ Successfully scraped: {success_count} movies")
    print(f"⏭️  Skipped (already in DB): {skip_count} movies")
    print(f"❌ Failed: {fail_count} movies")
    print(f"📊 Total in database: {success_count + skip_count} movies")
    
    # Database info
    db_file = 'movies.db'
    if os.path.exists(db_file):
        db_size = os.path.getsize(db_file) / 1024  # Convert to KB
        print(f"\n📁 Database file: {db_file}")
        print(f"💾 Database size: {db_size:.2f} KB ({db_size/1024:.2f} MB)")
    
    # Show some stats
    print("\n[3/3] Database Statistics:")
    db.cursor.execute('SELECT COUNT(*) FROM movies')
    total_movies = db.cursor.fetchone()[0]
    
    db.cursor.execute('SELECT COUNT(*) FROM movies WHERE has_vomit = 1')
    vomit_movies = db.cursor.fetchone()[0]
    
    db.cursor.execute('SELECT COUNT(*) FROM vomit_timestamps')
    total_timestamps = db.cursor.fetchone()[0]
    
    print(f"  Total movies: {total_movies}")
    print(f"  Movies with vomit: {vomit_movies}")
    print(f"  Total timestamps: {total_timestamps}")
    
    # Close connections
    scraper.close()
    db.close()
    
    print("\n✓ Database saved successfully!")
    print("="*70)

if __name__ == "__main__":
    # Scrape first 100 movies
    bulk_scrape_movies(max_movies=100, delay=2)
