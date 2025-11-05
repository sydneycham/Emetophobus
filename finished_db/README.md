# Movie Vomit Database

A production-ready system for scraping, storing, and searching movie vomit trigger warnings from DoesTheDogDie.com.

## 🎯 Features

- ✅ **Automated Daily Updates** - Scrapes new movies automatically
- ✅ **Desktop GUI** - Simple search interface
- ✅ **Smart Deduplication** - Automatically handles duplicates
- ✅ **Timestamp Consolidation** - Merges similar timestamps
- ✅ **Production Architecture** - Modular, testable, scalable
- ✅ **Comprehensive Logging** - Track all operations
- ✅ **Ready for Web** - Easy to add API/website later

## 📁 Project Structure

```
movie-vomit-db/
├── src/                      # Core application code
│   ├── database.py          # Database operations
│   ├── scraper.py           # Web scraping
│   └── utils.py             # Utility functions
├── automation/               # Automated tasks
│   ├── daily_scraper.py    # Daily update script
│   └── scheduler.py        # Task scheduler
├── gui/                     # Desktop GUI
│   └── main.py             # Tkinter interface
├── scripts/                 # Setup & maintenance scripts
│   └── setup_database.py   # Initialize database
├── data/                    # Database storage
│   └── movies.db           # SQLite database
├── logs/                    # Application logs
└── config.py               # Configuration settings
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
python scripts/setup_database.py --movies 100
```

This will scrape the first 100 movies and create your database.

### 3. Launch GUI

```bash
python gui/main.py
```

### 4. Set Up Automated Daily Updates

```bash
python automation/scheduler.py
```

This will run continuously and scrape new movies daily at 2 AM (configurable in `config.py`).

## 📊 Usage Examples

### Manual Scraping

```python
from src.database import MovieDatabase
from src.scraper import MovieScraper
import config

db = MovieDatabase(str(config.DATABASE_PATH))
scraper = MovieScraper(config.SCRAPER_CONFIG)

# Scrape a specific movie
movie_data = scraper.scrape_movie("https://www.doesthedogdie.com/media/1031561")
if movie_data:
    db.add_movie(**movie_data)

db.close()
scraper.close()
```

### Search Database

```python
from src.database import MovieDatabase
import config

db = MovieDatabase(str(config.DATABASE_PATH))

# Search for movies
results = db.search_movies("Exorcist")
for movie in results:
    print(movie)

# Get all movies with vomit
vomit_movies = db.get_all_movies_with_vomit()
for movie in vomit_movies:
    print(f"{movie[1]} ({movie[2]})")  # title, year

# Get statistics
stats = db.get_stats()
print(f"Total movies: {stats['total_movies']}")
print(f"Movies with vomit: {stats['movies_with_vomit']}")

db.close()
```

## ⚙️ Configuration

Edit `config.py` to customize:

- **Request delay**: Time between scraping requests
- **Daily scrape time**: When to run automated updates
- **Max daily movies**: Limit for daily updates
- **Timestamp tolerance**: How close timestamps can be before merging
- **Database location**: Where to store data
- **Log settings**: Logging level and format

## 🔄 Daily Automation

The system can automatically scrape new movies daily:

### Option 1: Python Scheduler (Simple)

```bash
python automation/scheduler.py
```

Keep this running in the background (or use a process manager like `supervisor` or `systemd`).

### Option 2: Cron Job (Linux/Mac)

```bash
# Add to crontab
0 2 * * * cd /path/to/movie-vomit-db && python automation/daily_scraper.py
```

### Option 3: Task Scheduler (Windows)

Create a Windows Task Scheduler task to run `automation/daily_scraper.py` daily.

## 🖥️ GUI Features

The desktop GUI provides:
- Search movies by title
- View all movies with vomit triggers
- See timestamps for each movie
- Database statistics
- Direct links to DoesTheDogDie.com

## 🌐 Future: Website/API

The architecture is ready for a web API. To add one:

1. Create `api/app.py` with FastAPI or Flask
2. Add routes for search, list, stats
3. Deploy to cloud (Heroku, AWS, etc.)

Example API structure (to be implemented):

```
GET /api/movies              # List all movies
GET /api/movies?search=term  # Search movies
GET /api/movies/{id}         # Get specific movie
GET /api/stats               # Database statistics
```

## 📈 Database Size

Expected sizes:
- **100 movies**: ~50-100 KB
- **500 movies**: ~250-500 KB
- **1,000 movies**: ~0.5-1 MB
- **10,000 movies**: ~5-10 MB

Very lightweight! The database only stores metadata and timestamps, not full website content.

## 🔧 Maintenance

### Backup Database

```bash
cp data/movies.db data/backups/movies_$(date +%Y%m%d).db
```

### Remove Duplicates

```python
from src.database import MovieDatabase
import config

db = MovieDatabase(str(config.DATABASE_PATH))
removed = db.remove_duplicates()
print(f"Removed {removed} duplicates")
db.close()
```

### View Logs

```bash
tail -f logs/scraper.log
```

## 🧪 Testing

To add tests (future):

```bash
pip install pytest pytest-cov
pytest tests/
```

## 📝 Best Practices

1. **Be respectful**: Default 2-second delay between requests
2. **Monitor logs**: Check `logs/scraper.log` regularly
3. **Backup database**: Regular backups to prevent data loss
4. **Start small**: Test with 10-20 movies before scaling
5. **Rate limiting**: Don't scrape more than 500 movies per day

## 🤝 Contributing

This is designed as a personal project, but feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

For educational/personal use. Respect DoesTheDogDie.com's terms of service.

## 🎯 Roadmap

- [x] Core scraping functionality
- [x] Database management
- [x] Automated daily updates
- [x] Desktop GUI
- [ ] Web API
- [ ] Public website
- [ ] Mobile app
- [ ] Browser extension

## 💡 Why This Project?

Help people with emetophobia (fear of vomit) enjoy movies without anxiety. By consolidating trigger warnings and timestamps, users can:
- Quickly check if a movie has vomit scenes
- Know exactly when to skip ahead
- Make informed viewing decisions

---

**Happy vomit-free movie watching! 🎬✨**
