from movie_scraper import MovieDatabase

# Initialize database
db = MovieDatabase('movies.db')

print("="*70)
print("DATABASE CLEANUP TOOL")
print("="*70)

# Show current state
db.cursor.execute('SELECT COUNT(*) FROM movies')
total = db.cursor.fetchone()[0]
print(f"\nTotal movies in database: {total}")

# Find and remove duplicates
print("\n" + "="*70)
print("CHECKING FOR DUPLICATES...")
print("="*70)

db.remove_duplicates()

# Show final state
db.cursor.execute('SELECT COUNT(*) FROM movies')
total_after = db.cursor.fetchone()[0]
print(f"\n" + "="*70)
print(f"Total movies after cleanup: {total_after}")
print(f"Movies removed: {total - total_after}")
print("="*70)

db.close()
