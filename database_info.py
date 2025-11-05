import sqlite3
import os
import json

def get_database_info(db_path='movies.db'):
    """Get comprehensive information about the database"""
    
    if not os.path.exists(db_path):
        print(f"❌ Database file '{db_path}' not found!")
        return
    
    # File size
    db_size_bytes = os.path.getsize(db_path)
    db_size_kb = db_size_bytes / 1024
    db_size_mb = db_size_kb / 1024
    
    print("="*70)
    print("DATABASE INFORMATION")
    print("="*70)
    
    print(f"\n📁 File Information:")
    print(f"  Location: {os.path.abspath(db_path)}")
    print(f"  Size: {db_size_bytes:,} bytes")
    print(f"        {db_size_kb:.2f} KB")
    print(f"        {db_size_mb:.2f} MB")
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) FROM movies')
    total_movies = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM movies WHERE has_vomit = 1')
    vomit_movies = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM movies WHERE has_vomit = 0')
    no_vomit_movies = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM vomit_timestamps')
    total_timestamps = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(COUNT) FROM (SELECT COUNT(*) as COUNT FROM vomit_timestamps GROUP BY movie_id)')
    avg_timestamps_result = cursor.fetchone()[0]
    avg_timestamps = avg_timestamps_result if avg_timestamps_result else 0
    
    print(f"\n📊 Content Statistics:")
    print(f"  Total movies: {total_movies}")
    print(f"  Movies with vomit: {vomit_movies} ({vomit_movies/max(total_movies, 1)*100:.1f}%)")
    print(f"  Movies without vomit: {no_vomit_movies} ({no_vomit_movies/max(total_movies, 1)*100:.1f}%)")
    print(f"  Total vomit timestamps: {total_timestamps}")
    print(f"  Avg timestamps per movie: {avg_timestamps:.1f}")
    
    # Recent additions
    print(f"\n📅 Recent Additions (Last 5):")
    cursor.execute('''
        SELECT title, year, has_vomit, date_added 
        FROM movies 
        ORDER BY date_added DESC 
        LIMIT 5
    ''')
    for title, year, has_vomit, date_added in cursor.fetchall():
        vomit_status = "✓ Has vomit" if has_vomit else "✗ No vomit"
        print(f"  • {title} ({year}) - {vomit_status}")
    
    # Movies with most timestamps
    print(f"\n🎬 Movies with Most Vomit Timestamps:")
    cursor.execute('''
        SELECT m.title, m.year, COUNT(v.id) as timestamp_count
        FROM movies m
        JOIN vomit_timestamps v ON m.id = v.movie_id
        GROUP BY m.id
        ORDER BY timestamp_count DESC
        LIMIT 5
    ''')
    for title, year, count in cursor.fetchall():
        print(f"  • {title} ({year}): {count} timestamps")
    
    conn.close()
    
    # Estimate size for different counts
    if total_movies > 0:
        print(f"\n📈 Size Estimates:")
        bytes_per_movie = db_size_bytes / total_movies
        print(f"  Avg per movie: {bytes_per_movie:.0f} bytes ({bytes_per_movie/1024:.2f} KB)")
        
        for target in [100, 500, 1000, 5000, 10000]:
            estimated_size_mb = (bytes_per_movie * target) / (1024 * 1024)
            print(f"  {target:,} movies: ~{estimated_size_mb:.2f} MB")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    get_database_info('movies.db')
