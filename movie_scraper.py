import httpx
from bs4 import BeautifulSoup
import sqlite3
import re
from datetime import datetime, timedelta

class MovieDatabase:
    def __init__(self, db_name='movies.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        """Create tables for movies and timestamps"""
        # Movies table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER,
                url TEXT UNIQUE,
                has_vomit BOOLEAN NOT NULL,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Timestamps table (one movie can have multiple timestamps)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS vomit_timestamps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                description TEXT,
                FOREIGN KEY (movie_id) REFERENCES movies (id)
            )
        ''')
        
        self.conn.commit()
        print("Database tables created successfully!")
    
    def add_movie(self, title, year=None, url=None, has_vomit=False, timestamps=None, update_if_exists=True):
        """
        Add a movie to the database. If movie exists, update it.
        
        Args:
            title: Movie title
            year: Release year
            url: URL from Does The Dog Die
            has_vomit: Whether movie contains vomit
            timestamps: List of timestamps
            update_if_exists: If True, updates existing movie. If False, skips duplicates.
        """
        # Check if movie already exists (by URL or title+year)
        existing_movie = None
        
        if url:
            self.cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
            existing_movie = self.cursor.fetchone()
        
        if not existing_movie and title:
            if year:
                self.cursor.execute('SELECT id FROM movies WHERE title = ? AND year = ?', (title, year))
            else:
                self.cursor.execute('SELECT id FROM movies WHERE title = ?', (title,))
            existing_movie = self.cursor.fetchone()
        
        if existing_movie:
            movie_id = existing_movie[0]
            if update_if_exists:
                # Update existing movie
                self.cursor.execute('''
                    UPDATE movies 
                    SET title = ?, year = ?, url = ?, has_vomit = ?
                    WHERE id = ?
                ''', (title, year, url, has_vomit, movie_id))
                
                # Delete old timestamps
                self.cursor.execute('DELETE FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
                
                print(f"Movie '{title}' already exists. Updating with ID: {movie_id}")
            else:
                print(f"Movie '{title}' already exists with ID: {movie_id}. Skipping.")
                return movie_id
        else:
            # Insert new movie
            try:
                self.cursor.execute('''
                    INSERT INTO movies (title, year, url, has_vomit)
                    VALUES (?, ?, ?, ?)
                ''', (title, year, url, has_vomit))
                movie_id = self.cursor.lastrowid
                print(f"Movie '{title}' added successfully with ID: {movie_id}")
            except sqlite3.IntegrityError as e:
                print(f"Error adding movie: {e}")
                return None
        
        # Add timestamps if vomit exists
        if has_vomit and timestamps:
            for timestamp in timestamps:
                if isinstance(timestamp, dict):
                    self.cursor.execute('''
                        INSERT INTO vomit_timestamps (movie_id, timestamp, description)
                        VALUES (?, ?, ?)
                    ''', (movie_id, timestamp.get('time'), timestamp.get('description', '')))
                else:
                    # If timestamps is just a list of time strings
                    self.cursor.execute('''
                        INSERT INTO vomit_timestamps (movie_id, timestamp)
                        VALUES (?, ?)
                    ''', (movie_id, timestamp))
        
        self.conn.commit()
        return movie_id
    
    def get_movie(self, movie_id):
        """Get movie details including timestamps"""
        self.cursor.execute('SELECT * FROM movies WHERE id = ?', (movie_id,))
        movie = self.cursor.fetchone()
        
        if movie:
            self.cursor.execute('SELECT timestamp, description FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
            timestamps = self.cursor.fetchall()
            return {
                'id': movie[0],
                'title': movie[1],
                'year': movie[2],
                'url': movie[3],
                'has_vomit': bool(movie[4]),
                'date_added': movie[5],
                'timestamps': timestamps
            }
        return None
    
    def search_movies(self, search_term):
        """Search movies by title"""
        self.cursor.execute('''
            SELECT * FROM movies WHERE title LIKE ?
        ''', (f'%{search_term}%',))
        return self.cursor.fetchall()
    
    def get_all_movies_with_vomit(self):
        """Get all movies that have vomit"""
        self.cursor.execute('''
            SELECT m.*, GROUP_CONCAT(v.timestamp, ', ') as timestamps
            FROM movies m
            LEFT JOIN vomit_timestamps v ON m.id = v.movie_id
            WHERE m.has_vomit = 1
            GROUP BY m.id
        ''')
        return self.cursor.fetchall()
    
    def delete_movie(self, movie_id):
        """Delete a movie and all its timestamps"""
        self.cursor.execute('DELETE FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
        self.cursor.execute('DELETE FROM movies WHERE id = ?', (movie_id,))
        self.conn.commit()
        print(f"Movie ID {movie_id} deleted successfully!")
    
    def remove_duplicates(self):
        """
        Remove duplicate movies based on title and year.
        Keeps the most recent entry for each duplicate.
        """
        # Find duplicates
        self.cursor.execute('''
            SELECT title, year, COUNT(*) as count
            FROM movies
            GROUP BY title, year
            HAVING count > 1
        ''')
        duplicates = self.cursor.fetchall()
        
        if not duplicates:
            print("No duplicates found!")
            return
        
        print(f"Found {len(duplicates)} duplicate movie entries:")
        
        removed_count = 0
        for title, year, count in duplicates:
            print(f"\n'{title}' ({year}): {count} entries")
            
            # Get all entries for this movie
            self.cursor.execute('''
                SELECT id, date_added FROM movies 
                WHERE title = ? AND year = ?
                ORDER BY date_added DESC
            ''', (title, year))
            entries = self.cursor.fetchall()
            
            # Keep the most recent one, delete the rest
            keep_id = entries[0][0]
            print(f"  Keeping ID {keep_id} (most recent)")
            
            for movie_id, date_added in entries[1:]:
                print(f"  Deleting ID {movie_id}")
                self.delete_movie(movie_id)
                removed_count += 1
        
        print(f"\nRemoved {removed_count} duplicate entries!")
    
    def close(self):
        """Close database connection"""
        self.conn.close()


def consolidate_timestamps(timestamps, tolerance_minutes=3):
    """
    Consolidate timestamps that are within tolerance_minutes of each other.
    Returns a list of unique timestamps.
    """
    if not timestamps:
        return []
    
    def timestamp_to_seconds(ts):
        """Convert timestamp string to total seconds"""
        parts = ts.split(':')
        if len(parts) == 2:  # MM:SS format
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:  # HH:MM:SS format
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        return 0
    
    def seconds_to_timestamp(seconds):
        """Convert seconds back to HH:MM:SS format"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    # Convert all timestamps to seconds and remove exact duplicates
    timestamp_seconds = []
    seen = set()
    for ts in timestamps:
        seconds = timestamp_to_seconds(ts)
        if seconds not in seen:
            timestamp_seconds.append(seconds)
            seen.add(seconds)
    
    # Sort timestamps
    timestamp_seconds.sort()
    
    if not timestamp_seconds:
        return []
    
    # Consolidate timestamps within tolerance
    consolidated = [timestamp_seconds[0]]
    tolerance_seconds = tolerance_minutes * 60
    
    for current in timestamp_seconds[1:]:
        # Check if current timestamp is within tolerance of the last consolidated timestamp
        if current - consolidated[-1] > tolerance_seconds:
            consolidated.append(current)
    
    # Convert back to timestamp format
    return [seconds_to_timestamp(s) for s in consolidated]


class DoesTheDogDieScraper:
    def __init__(self):
        self.client = httpx.Client(
            http2=True,
            follow_redirects=True,
            headers={
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )
    
    def scrape_movie(self, url):
        """Scrape movie data from Does The Dog Die"""
        response = self.client.get(url)
        
        if response.status_code != 200:
            print(f"Failed to fetch page: {response.status_code}")
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract title - try multiple methods
        title_text = "Unknown"
        year = None
        
        # Method 1: Try <title> tag first (often has full info)
        title_tag = soup.find('title')
        if title_tag:
            title_text = title_tag.get_text(strip=True)
        
        # Method 2: Try <h1> tag
        if title_text == "Unknown":
            h1 = soup.find('h1')
            if h1:
                title_text = h1.get_text(strip=True)
        
        # Method 3: Try meta tags
        if title_text == "Unknown":
            meta_title = soup.find('meta', property='og:title')
            if meta_title and meta_title.get('content'):
                title_text = meta_title.get('content')
        
        # Extract year from title
        # Common patterns: "Movie Title (2025)", "Movie Title (Movie, 2025)", "Movie Title - 2025"
        year_patterns = [
            r'\((?:Movie|Film|TV|Series),?\s*(\d{4})\)',  # (Movie, 2025) or (Movie 2025)
            r'\((\d{4})\)',  # (2025)
            r'\s*[–-]\s*(\d{4})',  # - 2025 or – 2025
            r'\b(19\d{2}|20\d{2})\b'  # Any 4-digit year 1900-2099
        ]
        
        for pattern in year_patterns:
            year_match = re.search(pattern, title_text)
            if year_match:
                year = int(year_match.group(1))
                break
        
        # Clean up title - remove year and type info in parentheses
        # "Bring Her Back (Movie, 2025)" -> "Bring Her Back"
        title_clean = re.sub(r'\s*\([^)]*\d{4}[^)]*\)', '', title_text)
        title_clean = re.sub(r'\s*\(\s*(?:Movie|Film|TV|Series)\s*\)', '', title_clean, flags=re.I)
        title_clean = re.sub(r'\s*[–-]\s*\d{4}', '', title_clean)
        title_clean = title_clean.strip()
        
        if title_clean:
            title_text = title_clean
        
        # Look for vomit section and timestamps
        has_vomit = False
        timestamps = []
        
        # Search for vomit mentions
        for element in soup.find_all(['div', 'section', 'li', 'span', 'p']):
            text = element.get_text()
            if 'vomit' in text.lower():
                has_vomit = True
                # Extract timestamps (formats like 00:00, 0:00:00, etc.)
                found_timestamps = re.findall(r'\d+:\d+(?::\d+)?', text)
                if found_timestamps:
                    timestamps.extend(found_timestamps)
        
        # Consolidate duplicate/similar timestamps
        timestamps = consolidate_timestamps(timestamps, tolerance_minutes=3)
        
        return {
            'title': title_text,
            'year': year,
            'url': url,
            'has_vomit': has_vomit,
            'timestamps': timestamps
        }
    
    def close(self):
        self.client.close()


# Example usage
if __name__ == "__main__":
    # Initialize database
    db = MovieDatabase('movies.db')
    
    # Initialize scraper
    scraper = DoesTheDogDieScraper()
    
    # Example: Scrape a movie
    movie_url = "https://www.doesthedogdie.com/media/1031561"
    print(f"Scraping {movie_url}...")
    
    movie_data = scraper.scrape_movie(movie_url)
    
    if movie_data:
        print(f"\nScraped data:")
        print(f"Title: {movie_data['title']}")
        print(f"Year: {movie_data['year']}")
        print(f"Has vomit: {movie_data['has_vomit']}")
        print(f"Timestamps: {movie_data['timestamps']}")
        
        # Add to database
        db.add_movie(
            title=movie_data['title'],
            year=movie_data['year'],
            url=movie_data['url'],
            has_vomit=movie_data['has_vomit'],
            timestamps=movie_data['timestamps']
        )
    
    # Example: Query the database
    print("\n" + "="*50)
    print("Movies with vomit:")
    print("="*50)
    movies = db.get_all_movies_with_vomit()
    for movie in movies:
        print(f"\n{movie[1]} ({movie[2]})")
        print(f"Timestamps: {movie[6] if movie[6] else 'None found'}")
    
    # Close connections
    scraper.close()
    db.close()
