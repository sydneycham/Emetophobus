"""
Simple GUI for searching the Movie Vomit Database
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from src.database import MovieDatabase


class MovieDatabaseGUI:
    """Simple GUI for searching movies"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Vomit Database")
        self.root.geometry("800x600")
        
        # Initialize database
        self.db = MovieDatabase(str(config.DATABASE_PATH))
        
        # Create UI
        self.create_widgets()
        
        # Load initial stats
        self.update_stats()
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Top frame - Search
        search_frame = ttk.Frame(self.root, padding="10")
        search_frame.pack(fill=tk.X)
        
        ttk.Label(search_frame, text="Search Movies:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.search_movies())
        
        ttk.Button(search_frame, text="Search", command=self.search_movies).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Show All With Vomit", command=self.show_all_vomit).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Clear", command=self.clear_results).pack(side=tk.LEFT, padx=5)
        
        # Middle frame - Results
        results_frame = ttk.Frame(self.root, padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(results_frame, text="Results:").pack(anchor=tk.W)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, width=80, height=25)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Bottom frame - Stats
        stats_frame = ttk.Frame(self.root, padding="10")
        stats_frame.pack(fill=tk.X)
        
        self.stats_label = ttk.Label(stats_frame, text="")
        self.stats_label.pack(side=tk.LEFT)
        
        ttk.Button(stats_frame, text="Refresh Stats", command=self.update_stats).pack(side=tk.RIGHT, padx=5)
    
    def search_movies(self):
        """Search for movies"""
        search_term = self.search_entry.get().strip()
        
        if not search_term:
            messagebox.showwarning("Empty Search", "Please enter a search term")
            return
        
        results = self.db.search_movies(search_term)
        
        self.results_text.delete(1.0, tk.END)
        
        if not results:
            self.results_text.insert(tk.END, f"No movies found matching '{search_term}'\n")
            return
        
        self.results_text.insert(tk.END, f"Found {len(results)} movie(s) matching '{search_term}':\n\n")
        
        for movie in results:
            movie_id, title, year, url, has_vomit, date_added, last_updated = movie
            
            self.results_text.insert(tk.END, f"{'='*60}\n")
            self.results_text.insert(tk.END, f"Title: {title}\n")
            self.results_text.insert(tk.END, f"Year: {year if year else 'Unknown'}\n")
            self.results_text.insert(tk.END, f"Has Vomit: {'YES' if has_vomit else 'NO'}\n")
            
            if has_vomit:
                # Get timestamps
                self.db.cursor.execute(
                    'SELECT timestamp FROM vomit_timestamps WHERE movie_id = ?',
                    (movie_id,)
                )
                timestamps = [t[0] for t in self.db.cursor.fetchall()]
                if timestamps:
                    self.results_text.insert(tk.END, f"Timestamps: {', '.join(timestamps)}\n")
            
            self.results_text.insert(tk.END, f"URL: {url}\n\n")
    
    def show_all_vomit(self):
        """Show all movies with vomit"""
        movies = self.db.get_all_movies_with_vomit()
        
        self.results_text.delete(1.0, tk.END)
        
        if not movies:
            self.results_text.insert(tk.END, "No movies with vomit found in database\n")
            return
        
        self.results_text.insert(tk.END, f"Found {len(movies)} movie(s) with vomit:\n\n")
        
        for movie in movies:
            movie_id, title, year, url, has_vomit, date_added, last_updated, timestamps = movie
            
            self.results_text.insert(tk.END, f"• {title} ({year if year else 'Unknown'})\n")
            if timestamps:
                self.results_text.insert(tk.END, f"  Timestamps: {timestamps}\n")
            self.results_text.insert(tk.END, f"  URL: {url}\n\n")
    
    def clear_results(self):
        """Clear search results"""
        self.results_text.delete(1.0, tk.END)
        self.search_entry.delete(0, tk.END)
    
    def update_stats(self):
        """Update database statistics"""
        stats = self.db.get_stats()
        self.stats_label.config(
            text=f"Database Stats - Total Movies: {stats['total_movies']} | "
                 f"With Vomit: {stats['movies_with_vomit']} | "
                 f"Timestamps: {stats['total_timestamps']}"
        )
    
    def on_closing(self):
        """Handle window closing"""
        self.db.close()
        self.root.destroy()


def main():
    """Run the GUI"""
    root = tk.Tk()
    app = MovieDatabaseGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
