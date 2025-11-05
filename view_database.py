from movie_scraper import MovieDatabase

db = MovieDatabase('movies.db')

print("="*70)
print("MOVIE DATABASE - ALL ENTRIES")
print("="*70)

# Get all movies
db.cursor.execute('SELECT * FROM movies')
all_movies = db.cursor.fetchall()

if not all_movies:
    print("\nNo movies in database yet!")
else:
    for movie in all_movies:
        movie_id, title, year, url, has_vomit, date_added = movie
        
        print(f"\n{'='*70}")
        print(f"Title: {title}")
        print(f"Year: {year}")
        print(f"Has Vomit: {'YES' if has_vomit else 'NO'}")
        print(f"URL: {url}")
        print(f"Date Added: {date_added}")
        
        if has_vomit:
            # Get timestamps for this movie
            db.cursor.execute('SELECT timestamp, description FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
            timestamps = db.cursor.fetchall()
            
            if timestamps:
                print(f"Timestamps:")
                for ts, desc in timestamps:
                    print(f"  - {ts}" + (f" ({desc})" if desc else ""))
            else:
                print("Timestamps: None recorded")

print(f"\n{'='*70}")
print(f"Total movies: {len(all_movies)}")
movies_with_vomit = sum(1 for m in all_movies if m[4])
print(f"Movies with vomit: {movies_with_vomit}")
print("="*70)

db.close()
