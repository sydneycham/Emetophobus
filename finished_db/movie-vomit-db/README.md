# Movie Vomit Database

A web scraping system to build a database of movies with vomit triggers from DoesTheDogDie.com

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd movie-vomit-db
pip install -r requirements.txt
```

### 2. Scrape Movies by ID Range
```bash
# Scrape IDs 1-1000 (default)
python scripts/setup_database.py

# Or customize the range
python scripts/setup_database.py --start-id 1 --end-id 500
```

### 3. View Your Database
```python
from src.database import MovieDatabase

db = MovieDatabase('data/movies.db')
stats = db.get_stats()
print(f"Total movies: {stats['total_movies']}")
print(f"Movies with vomit: {stats['movies_with_vomit']}")
db.close()
```

## 📊 How It Works

The scraper works by scanning DoesTheDogDie.com URLs systematically:

- Movie URLs follow the pattern: `https://www.doesthedogdie.com/media/[ID]`
- IDs are sequential numbers (1, 2, 3, ... 1031561, etc.)
- The scraper tries each ID and only saves valid movies
- Not all IDs have movies (404s are normal and expected)

### Example:
```bash
# Scan IDs 1-1000
python scripts/setup_database.py --start-id 1 --end-id 1000
```

**Expected output:**
- ✓ ~60-80% of IDs will have valid movies
- ⚠️ ~20-40% will be empty (404) - this is normal
- Each valid movie is saved with:
  - Title and year
  - Vomit trigger status (yes/no)
  - Timestamps of vomit scenes

## 📁 Project Structure

```
movie-vomit-db/
├── src/                    # Core modules
│   ├── database.py        # Database operations
│   ├── scraper.py         # Web scraping logic
│   └── __init__.py
│
├── scripts/                # Utility scripts
│   └── setup_database.py  # Initialize and populate database
│
├── automation/             # Automated tasks (future)
│   └── daily_scraper.py   # Daily updates
│
├── gui/                    # Desktop interface (future)
│   └── main.py           # Search GUI
│
├── data/                   # Database storage
│   └── movies.db         # SQLite database
│
├── logs/                   # Application logs
│   └── scraper.log
│
├── config.py              # All settings
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Request delay (be respectful to the server!)
SCRAPER_CONFIG = {
    'request_delay': 2,  # Seconds between requests
    'timeout': 30,
}

# Timestamp consolidation
TIMESTAMP_TOLERANCE_MINUTES = 3  # Merge similar timestamps

# Database location
DATABASE_PATH = PROJECT_ROOT / 'data' / 'movies.db'
```

## 💾 Database Schema

### Movies Table
```sql
CREATE TABLE movies (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    year INTEGER,
    url TEXT UNIQUE NOT NULL,
    has_vomit BOOLEAN NOT NULL,
    date_added TIMESTAMP,
    date_updated TIMESTAMP
)
```

### Vomit Timestamps Table
```sql
CREATE TABLE vomit_timestamps (
    id INTEGER PRIMARY KEY,
    movie_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY (movie_id) REFERENCES movies(id)
)
```

## 🎯 Common Tasks

### Scrape Specific ID Range
```bash
# Recent movies (around ID 1031000 as of Oct 2025)
python scripts/setup_database.py --start-id 1030000 --end-id 1032000

# Older movies
python scripts/setup_database.py --start-id 1 --end-id 10000
```

### Search for a Movie
```python
from src.database import MovieDatabase

db = MovieDatabase('data/movies.db')
results = db.search_movies("Exorcist")

for movie in results:
    print(f"{movie[1]} ({movie[2]})")  # title, year

db.close()
```

### Get All Movies with Vomit
```python
from src.database import MovieDatabase

db = MovieDatabase('data/movies.db')
vomit_movies = db.get_all_movies_with_vomit()

for movie in vomit_movies:
    title, year, timestamps = movie[1], movie[2], movie[6]
    print(f"{title} ({year}): {timestamps}")

db.close()
```

### Add a Movie Manually
```python
from src.database import MovieDatabase

db = MovieDatabase('data/movies.db')
db.add_movie(
    title="The Exorcist",
    year=1973,
    url="https://www.doesthedogdie.com/media/123",
    has_vomit=True,
    timestamps=["00:45:30", "01:20:15"]
)
db.close()
```

## 📈 Expected Results

When scanning IDs 1-1000:
- **Scan time**: ~35-40 minutes (2 sec delay between requests)
- **Valid movies**: ~600-800 movies
- **Empty IDs**: ~200-400 (normal - not all IDs exist)
- **Database size**: ~100-150 KB

## ⚠️ Important Notes

### Rate Limiting
- Default delay is **2 seconds** between requests
- Do NOT reduce this delay - be respectful to DoesTheDogDie.com
- The site may block you if you scrape too aggressively

### Authentication
- As of October 2025, browsing trigger lists requires login
- **Solution**: We scrape by ID range instead
- Individual movie pages don't require authentication

### Error Handling
- **404 errors are normal** - not all IDs have movies
- The scraper continues even when IDs are invalid
- All errors are logged to `logs/scraper.log`

## 🔧 Troubleshooting

### "Movie not found (404)"
This is **normal**! Not all IDs have movies. The scraper will continue.

### "Database locked"
Close any other programs accessing the database file.

### Slow scraping
This is intentional! The 2-second delay prevents overloading the server.

### No movies found
Try a different ID range. Recent movies are around ID 1031000.

## 📊 Database Statistics

Check your database stats:

```python
from src.database import MovieDatabase

db = MovieDatabase('data/movies.db')
stats = db.get_stats()

print(f"Total movies: {stats['total_movies']}")
print(f"Movies with vomit: {stats['movies_with_vomit']}")
print(f"Movies without vomit: {stats['movies_without_vomit']}")
print(f"Total timestamps: {stats['total_timestamps']}")

db.close()
```

## 🎬 Next Steps

1. ✅ **Done**: Core scraping and database
2. 📝 **TODO**: Build GUI for searching
3. 📝 **TODO**: Create web API
4. 📝 **TODO**: Add daily automation
5. 📝 **TODO**: Create public website

## 📝 License

This is a personal project for educational purposes. Please respect DoesTheDogDie.com's terms of service and rate limits.

## 🤝 Best Practices

1. **Use delays**: Keep the 2-second delay between requests
2. **Start small**: Test with 100 movies before scaling up
3. **Back up**: Copy `data/movies.db` regularly
4. **Check logs**: Review `logs/scraper.log` for errors
5. **Monitor**: Watch the console output during scraping

---

Happy movie watching (vomit-free)! 🎬✨
