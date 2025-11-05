"""
Database module for movie vomit triggers
"""

import sqlite3
from typing import Optional, List, Dict, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MovieDatabase:
    """SQLite database for storing movie vomit trigger information"""
    
    def __init__(self, db_path: str = 'data/movies.db'):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self._create_tables()
        logger.info("Database tables created/verified")
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        
        # Movies table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER,
                url TEXT UNIQUE NOT NULL,
                has_vomit BOOLEAN NOT NULL DEFAULT 0,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Vomit timestamps table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS vomit_timestamps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                description TEXT,
                FOREIGN KEY (movie_id) REFERENCES movies (id) ON DELETE CASCADE
            )
        ''')
        
        # Create indexes for better query performance
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_movies_title ON movies (title)
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_movies_year ON movies (year)
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_movies_has_vomit ON movies (has_vomit)
        ''')
        
        self.conn.commit()
    
    def add_movie(self, title: str, year: Optional[int], url: str, 
                  has_vomit: bool, timestamps: List[str] = None,
                  update_if_exists: bool = True) -> Optional[int]:
        """
        Add a movie to the database
        
        Args:
            title: Movie title
            year: Release year
            url: DoesTheDogDie.com URL
            has_vomit: Whether movie contains vomit
            timestamps: List of vomit timestamps
            update_if_exists: Update if movie already exists
            
        Returns:
            Movie ID if successful, None otherwise
        """
        try:
            # Check if movie exists
            self.cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
            existing = self.cursor.fetchone()
            
            if existing:
                if update_if_exists:
                    movie_id = existing[0]
                    self.cursor.execute('''
                        UPDATE movies 
                        SET title = ?, year = ?, has_vomit = ?, date_updated = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (title, year, has_vomit, movie_id))
                    
                    # Delete old timestamps and add new ones
                    self.cursor.execute('DELETE FROM vomit_timestamps WHERE movie_id = ?', (movie_id,))
                    
                    if timestamps:
                        for ts in timestamps:
                            self.cursor.execute('''
                                INSERT INTO vomit_timestamps (movie_id, timestamp)
                                VALUES (?, ?)
                            ''', (movie_id, ts))
                    
                    self.conn.commit()
                    logger.debug(f"Updated movie: {title}")
                    return movie_id
                else:
                    logger.debug(f"Movie already exists: {title}")
                    return existing[0]
            
            # Insert new movie
            self.cursor.execute('''
                INSERT INTO movies (title, year, url, has_vomit)
                VALUES (?, ?, ?, ?)
            ''', (title, year, url, has_vomit))
            
            movie_id = self.cursor.lastrowid
            
            # Add timestamps if any
            if timestamps:
                for ts in timestamps:
                    self.cursor.execute('''
                        INSERT INTO vomit_timestamps (movie_id, timestamp)
                        VALUES (?, ?)
                    ''', (movie_id, ts))
            
            self.conn.commit()
            logger.debug(f"Added new movie: {title}")
            return movie_id
            
        except sqlite3.Error as e:
            logger.error(f"Database error adding movie: {e}")
            self.conn.rollback()
            return None
    
    def search_movies(self, query: str) -> List[Tuple]:
        """
        Search for movies by title
        
        Args:
            query: Search query
            
        Returns:
            List of matching movies
        """
        self.cursor.execute('''
            SELECT id, title, year, url, has_vomit, date_added
            FROM movies
            WHERE title LIKE ?
            ORDER BY title
        ''', (f'%{query}%',))
        
        return self.cursor.fetchall()
    
    def get_movie_by_id(self, movie_id: int) -> Optional[Dict]:
        """Get movie details by ID"""
        self.cursor.execute('''
            SELECT id, title, year, url, has_vomit, date_added
            FROM movies
            WHERE id = ?
        ''', (movie_id,))
        
        row = self.cursor.fetchone()
        if not row:
            return None
        
        # Get timestamps
        self.cursor.execute('''
            SELECT timestamp, description
            FROM vomit_timestamps
            WHERE movie_id = ?
            ORDER BY timestamp
        ''', (movie_id,))
        
        timestamps = [ts[0] for ts in self.cursor.fetchall()]
        
        return {
            'id': row[0],
            'title': row[1],
            'year': row[2],
            'url': row[3],
            'has_vomit': bool(row[4]),
            'date_added': row[5],
            'timestamps': timestamps
        }
    
    def get_all_movies_with_vomit(self) -> List[Tuple]:
        """Get all movies that have vomit triggers"""
        self.cursor.execute('''
            SELECT m.id, m.title, m.year, m.url, m.has_vomit, m.date_added,
                   GROUP_CONCAT(v.timestamp, ', ') as timestamps
            FROM movies m
            LEFT JOIN vomit_timestamps v ON m.id = v.movie_id
            WHERE m.has_vomit = 1
            GROUP BY m.id
            ORDER BY m.title
        ''')
        
        return self.cursor.fetchall()
    
    def movie_exists_by_url(self, url: str) -> bool:
        """Check if a movie exists by URL"""
        self.cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
        return self.cursor.fetchone() is not None
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        stats = {}
        
        self.cursor.execute('SELECT COUNT(*) FROM movies')
        stats['total_movies'] = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM movies WHERE has_vomit = 1')
        stats['movies_with_vomit'] = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM movies WHERE has_vomit = 0')
        stats['movies_without_vomit'] = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(*) FROM vomit_timestamps')
        stats['total_timestamps'] = self.cursor.fetchone()[0]
        
        return stats
    
    def delete_movie(self, movie_id: int) -> bool:
        """Delete a movie and its timestamps"""
        try:
            self.cursor.execute('DELETE FROM movies WHERE id = ?', (movie_id,))
            self.conn.commit()
            logger.info(f"Deleted movie ID: {movie_id}")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error deleting movie: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        self.conn.close()
        logger.info("Database connection closed")
