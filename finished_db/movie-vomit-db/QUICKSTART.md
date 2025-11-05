# 🚀 Quick Start Guide

## Get Started in 3 Steps

### Step 1: Install Dependencies (1 minute)

```bash
cd movie-vomit-db
pip install -r requirements.txt
```

### Step 2: Build Initial Database (5-10 minutes)

```bash
python scripts/setup_database.py --movies 100
```

This scrapes the first 100 movies. Grab a coffee! ☕

### Step 3: Launch the GUI

```bash
python gui/main.py
```

Search for movies and see which ones have vomit triggers!

---

## What's Next?

### Set Up Automated Daily Updates

Keep your database updated automatically:

```bash
python automation/scheduler.py
```

This runs in the background and scrapes new movies every day at 2 AM.

**Alternative: Run Once**
```bash
python automation/daily_scraper.py
```

---

## Common Commands

### Search from Command Line

```python
from src import MovieDatabase
import config

db = MovieDatabase(str(config.DATABASE_PATH))
movies = db.search_movies("Exorcist")
for movie in movies:
    print(movie)
db.close()
```

### Get Database Stats

```python
from src import MovieDatabase
import config

db = MovieDatabase(str(config.DATABASE_PATH))
stats = db.get_stats()
print(f"Total movies: {stats['total_movies']}")
print(f"Movies with vomit: {stats['movies_with_vomit']}")
db.close()
```

### Backup Database

```bash
# Linux/Mac
cp data/movies.db data/backups/movies_backup.db

# Windows
copy data\movies.db data\backups\movies_backup.db
```

---

## Configuration

Edit `config.py` to customize:

- **Request delay**: `SCRAPER_CONFIG['request_delay'] = 2` (seconds)
- **Daily time**: `AUTO_SCRAPE_TIME = '02:00'` (24-hour format)
- **Max movies/day**: `MAX_DAILY_MOVIES = 500`
- **Timestamp tolerance**: `TIMESTAMP_TOLERANCE_MINUTES = 3`

---

## Troubleshooting

### Database not found?
Make sure you ran `setup_database.py` first!

### GUI won't launch?
Tkinter should be built-in with Python. On Linux, you might need:
```bash
sudo apt-get install python3-tk
```

### Scraping too slow?
Reduce the delay in `config.py`:
```python
SCRAPER_CONFIG['request_delay'] = 1  # Minimum 1 second
```

### Want more movies?
```bash
python scripts/setup_database.py --movies 500
```

---

## Project Structure Explained

```
movie-vomit-db/
├── src/                    # Core code (database, scraper, utilities)
├── automation/             # Daily update scripts
├── gui/                    # Desktop search interface  
├── scripts/                # Setup & maintenance
├── data/                   # Database storage
│   └── movies.db          # Your movie database (created on first run)
├── logs/                   # Application logs
└── config.py              # All settings in one place
```

---

## Next Steps

1. ✅ Set up daily automation
2. ✅ Customize `config.py` for your needs
3. ✅ Build a web API (future)
4. ✅ Deploy to the cloud (future)
5. ✅ Create a public website (future)

---

## Need Help?

Check the full [README.md](README.md) for detailed documentation!

**Happy searching! 🎬**
