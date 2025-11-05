# Movie Vomit Trigger Database

A web scraping system to build a database of movies with vomit triggers and timestamps from DoesTheDogDie.com

## 📁 Files

### Core Files:
- **movie_scraper.py** - Main scraper and database classes
- **bulk_scraper.py** - Scrape multiple movies at once
- **database_info.py** - View database statistics and size
- **view_database.py** - View all movies in your database
- **cleanup_database.py** - Remove duplicate entries

### Example Files:
- **example_usage.py** - Basic usage examples
- **example_duplicate_handling.py** - Examples of handling duplicates
- **debug_scraper.py** - Debug tool for troubleshooting

## 🚀 Quick Start

### 1. Install Requirements
```bash
pip install httpx beautifulsoup4
```

### 2. Scrape First 100 Movies
```bash
python bulk_scraper.py
```

This will:
- Fetch movie URLs from the vomit trigger page
- Scrape each movie (with 2-second delay between requests)
- Save everything to `movies.db`
- Show progress and final statistics

### 3. View Your Database
```bash
python view_database.py
```

### 4. Check Database Size
```bash
python database_info.py
```

## 📊 Database Structure

### Movies Table
- `id` - Unique identifier
- `title` - Movie title
- `year` - Release year
- `url` - DoesTheDogDie.com URL
- `has_vomit` - Boolean (True/False)
- `date_added` - When added to database

### Vomit Timestamps Table
- `id` - Unique identifier
- `movie_id` - Links to movies table
- `timestamp` - Time of vomit scene (HH:MM:SS)
- `description` - Optional description

## 🎯 Common Tasks

### Scrape More Movies
```python
from bulk_scraper import bulk_scrape_movies

# Scrape 500 movies with 3-second delay
bulk_scrape_movies(max_movies=500, delay=3)
```

### Search for Specific Movie
```python
from movie_scraper import MovieDatabase

db = MovieDatabase('movies.db')
results = db.search_movies("Exorcist")
for movie in results:
    print(movie)
db.close()
```

### Manually Add a Movie
```python
from movie_scraper import MovieDatabase

db = MovieDatabase('movies.db')
db.add_movie(
    title="The Exorcist",
    year=1973,
    has_vomit=True,
    timestamps=["00:45:30", "01:20:15"]
)
db.close()
```

### Export Database
The database is saved as `movies.db` - this is a standard SQLite database file that you can:
- Copy to another computer
- Open with any SQLite viewer
- Query with SQL
- Back up easily

### View Movies with Vomit Only
```python
from movie_scraper import MovieDatabase

db = MovieDatabase('movies.db')
movies = db.get_all_movies_with_vomit()
for movie in movies:
    print(f"{movie[1]} ({movie[2]}): {movie[6]}")  # title, year, timestamps
db.close()
```

## ⚙️ Features

✅ **Automatic duplicate handling** - Updates existing movies instead of creating duplicates
✅ **Timestamp consolidation** - Merges timestamps within 3 minutes of each other
✅ **Year extraction** - Handles multiple title formats (Movie, 2025), (2025), etc.
✅ **Progress tracking** - See real-time progress while scraping
✅ **Error handling** - Continues scraping even if individual movies fail
✅ **Rate limiting** - Configurable delay between requests to be respectful to the server

## 📈 Database Size Estimates

Based on typical data:
- **100 movies**: ~50-100 KB
- **500 movies**: ~250-500 KB
- **1,000 movies**: ~0.5-1 MB
- **5,000 movies**: ~2.5-5 MB
- **10,000 movies**: ~5-10 MB

The database stays quite small because it only stores:
- Movie metadata (title, year, URL)
- Boolean vomit flag
- Consolidated timestamps (not the full website content)

## 🔧 Advanced Usage

### Change Timestamp Consolidation Window
```python
from movie_scraper import consolidate_timestamps

# 1-minute tolerance (stricter)
timestamps = consolidate_timestamps(timestamps, tolerance_minutes=1)

# 5-minute tolerance (more lenient)
timestamps = consolidate_timestamps(timestamps, tolerance_minutes=5)
```

### Skip Duplicates Instead of Updating
```python
db.add_movie(
    title="Movie Title",
    year=2025,
    has_vomit=True,
    timestamps=["00:10:00"],
    update_if_exists=False  # Skip if exists
)
```

### Delete Specific Movie
```python
db.delete_movie(movie_id=5)
```

### Clean Up All Duplicates
```bash
python cleanup_database.py
```

## 🎬 Example Output

```
==================================================
BULK MOVIE SCRAPER - Scraping up to 100 movies
==================================================

[1/3] Fetching list of movies with vomit triggers...
✓ Found 100 movie URLs to scrape

[2/3] Scraping movie data (with 2s delay between requests)...

[1/100] Scraping: https://www.doesthedogdie.com/media/1031561
  ✓ Successfully added: Bring Her Back (2025)
    Timestamps: 00:00:15, 00:18:55, 00:45:15, 01:00:55, 01:20:45, 01:36:40

[2/100] Scraping: https://www.doesthedogdie.com/media/21573
  ✓ Successfully added: IT Chapter Two (2019)
    Timestamps: 00:13:00, 01:34:00, 01:38:00, 01:51:00

...

==================================================
SCRAPING COMPLETE!
==================================================
✓ Successfully scraped: 98 movies
⏭️  Skipped (already in DB): 0 movies
❌ Failed: 2 movies
📊 Total in database: 98 movies

📁 Database file: movies.db
💾 Database size: 67.50 KB (0.07 MB)
```

## 🤝 Best Practices

1. **Be respectful**: Use delays between requests (default is 2 seconds)
2. **Start small**: Test with 10-20 movies before doing hundreds
3. **Back up your database**: Copy `movies.db` regularly
4. **Check progress**: Use `database_info.py` to see size and stats
5. **Handle errors**: The scraper continues even if some movies fail

## 💾 Backing Up Your Database

Simply copy the `movies.db` file:
```bash
cp movies.db movies_backup.db
```

Or move it to a safe location:
```bash
cp movies.db ~/Documents/movie_database_backup.db
```

## 🎯 Next Steps

1. Run `python bulk_scraper.py` to start building your database
2. Monitor with `python database_info.py` to see growth
3. View results with `python view_database.py`
4. When satisfied, expand to more movies!

Enjoy your vomit-free movie watching! 🎬✨
