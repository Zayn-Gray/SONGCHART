import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# -------- COLORS --------
BG_MAIN = "#8CA9FF"
BG_HEADER = "#FFF2C6"
BG_SECTION = "#AAC4F5"
BG_STATUS = "#FFF8DE"

TEXT_LIGHT = "#ffffff"
TEXT_DARK = "#2c3e50"
TEXT_BLUE = "#8DD8FF"



class SongChartSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Song Chart System")
        self.root.geometry("1400x800")
        self.root.minsize(1100, 650)
        self.root.maxsize(1600, 900)

        self.root.configure(bg=BG_MAIN)
         
        # Database
        self.conn = sqlite3.connect("songchart.db")
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.initialize_database()
        
        self.apply_styles()

        self.selected_song_id = None

        # UI
        self.create_header()
        self.create_input_section()
        self.create_button_section()
        self.create_status_bar()
        self.create_treeview_section()
        

        self.view_all_songs()

    # ---------------- DATABASE ----------------
    def initialize_database(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS songs (
                song_id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_title TEXT NOT NULL,
                artist TEXT NOT NULL,
                genre TEXT NOT NULL,
                rating INTEGER NOT NULL,
                date_added TEXT NOT NULL
            )
        """)
        self.conn.commit()

    # ---------------- UI ----------------
    def apply_styles(self):
        style = ttk.Style()

        # Use a stable default theme
        try:
            style.theme_use("default")
        except:
            pass

        # -------- TREEVIEW --------
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=28,
            borderwidth=0
        )

        style.map(
            "Treeview",
            # Keep your current selection colors
            background=[("selected", "!disabled")],
            foreground=[("selected", "!disabled")]
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )

        style.map(
            "Treeview.Heading",
            # Keep your current hover/active colors
            background=[("active", "!disabled")]
        )

        # -------- COMBOBOX --------
        style.configure(
            "TCombobox",
            font=("Segoe UI", 10),
            padding=4
        )

        # -------- BUTTONS --------
        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=6
        )
    
    def create_header(self):
        header = tk.Frame(self.root, bg=BG_HEADER, height=100)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Song Chart System",
            font=("Arial", 26, 'bold'),
            bg=BG_HEADER,
            fg=TEXT_DARK
        ).pack(expand=True)

    def create_input_section(self):
        frame = tk.Frame(self.root, bg=BG_SECTION, pady=20)
        frame.pack(fill='x', padx=20, pady=(20, 0))

        row1 = tk.Frame(frame, bg=BG_SECTION)
        row1.pack(fill='x', pady=5)

        tk.Label(row1, text="Song Title:", width=12, bg=BG_SECTION, font=("Arial", 10, "bold")).pack(side='left')
        self.song_title_entry = tk.Entry(row1)
        self.song_title_entry.pack(side='left', padx=5, fill='x', expand=True)

        tk.Label(row1, text="Artist:", width=12, bg=BG_SECTION, font=("Arial", 10, "bold")).pack(side='left', padx=(50, 5))
        self.artist_entry = tk.Entry(row1)
        self.artist_entry.pack(side='left', padx=5, fill='x', expand=True)


        row2 = tk.Frame(frame, bg=BG_SECTION)
        row2.pack(fill='x', pady=5)

        tk.Label(row2, text="Genre:", width=12, bg=BG_SECTION, font=("Arial", 10, "bold")).pack(side='left')
        self.genre_entry = tk.Entry(row2)
        self.genre_entry.pack(side='left', padx=5, fill='x', expand=True)


        rating_frame = tk.Frame(row2, bg=BG_SECTION)
        rating_frame.pack(side='left', padx=(50, 250))

        tk.Label(rating_frame, text="Rating:", width=12, bg=BG_SECTION, font=("Arial", 10, "bold")).pack(side='left')

        # Inside create_input_section
        self.rating_var = tk.IntVar(value=1)
        self.star_labels = []

        for i in range(1, 6):
            lbl = tk.Label(
                rating_frame,
                text="☆",
                font=("Segoe UI", 16),
                bg=BG_SECTION,
                cursor="hand2"
            )
            lbl.pack(side='left', padx=2)
            lbl.bind("<Button-1>", lambda e, v=i: self.update_stars(v))
            self.star_labels.append(lbl)

        self.update_stars(1)  # initialize first star as filled
        
        
        # --- Search Row ---
        search_frame = tk.Frame(frame, bg=BG_SECTION)
        search_frame.pack(fill='x', pady=(10, 5))

        # Search label
        tk.Label(
            search_frame,
            text="Search:",
            font=('Arial', 10, 'bold'),
            bg=BG_SECTION,
            anchor='w'
        ).pack(side='left', padx=(150,20))

        # Search entry
        self.search_entry = tk.Entry(search_frame, font=('Arial', 11))
        self.search_entry.pack(side='left', padx=5, fill='x', expand=True)


        # Search button
        search_btn = tk.Button(
            search_frame,
            text="Search",
            font=('Arial', 11, 'bold'),
            bg='#8e44ad',
            fg='white',
            width=12,
            command=self.search_songs
        )
        search_btn.pack(side='left', padx=(20,150), pady=0, ipady=1, fill='y')
        
        row1.pack(fill='x')
        row2.pack(fill='x')
        search_frame.pack(fill='x')


    def update_stars(self, value):
        self.rating_var.set(value)
        for i, lbl in enumerate(self.star_labels, start=1):
            lbl.config(text="★" if i <= value else "☆")


    def search_songs(self):
        """Search songs by keyword, Top N, or both with user-friendly handling."""
        user_input = self.search_entry.get().strip()

        if not user_input:
            messagebox.showwarning("Search Error", "Please enter a search keyword or 'Top N'")
            return

        try:
            # Clear existing Treeview rows
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Default values
            limit = None
            keyword = user_input
            lower_input = user_input.lower()

            # Detect Top N at the start
            if lower_input.startswith("top "):
                parts = lower_input.split(maxsplit=2)  # e.g., ["top", "5", "love"]
                try:
                    num = int(parts[1])
                    if num > 0:
                        limit = num
                except (IndexError, ValueError):
                    limit = None  # invalid number → ignore

                # Remaining keyword
                if len(parts) > 2:
                    keyword = parts[2]
                else:
                    keyword = ""  # no extra keyword

            # Build SQL query
            query = """
                SELECT song_id, song_title, artist, genre, rating, date_added
                FROM songs
            """
            params = ()

            if keyword:  # If there is a keyword
                query += """
                    WHERE song_title LIKE ?
                       OR genre LIKE ?
                       OR artist LIKE ?
                """
                like_keyword = f"%{keyword}%"
                params = (like_keyword, like_keyword, like_keyword)

            query += " ORDER BY rating DESC, song_title ASC"

            if limit:
                query += " LIMIT ?"
                params = params + (limit,)

            # Execute query
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()

            # Insert into Treeview
            rank = 1
            for song in results:
                self.tree.insert("", "end", values=(
                    song["song_id"],
                    rank,
                    song["song_title"],
                    song["artist"],
                    song["genre"],
                    self.rating_to_stars(song["rating"]),
                    song["date_added"]
                ))
                rank += 1

            # Update status label
            if not results:
                self.status_label.config(text="No songs found.")
            else:
                status_text = ""
                if limit:
                    status_text += f"Top {limit} "
                if keyword:
                    status_text += f"results for '{keyword}'"
                if not status_text:
                    status_text = "Showing all songs"
                status_text += f" | Total: {len(results)}"
                self.status_label.config(text=status_text)

        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Search failed:\n{err}")



    def create_button_section(self):
        # Outer frame (controls background & spacing)
        outer_frame = tk.Frame(self.root, bg=BG_SECTION, pady=15)
        outer_frame.pack(fill='x', padx=20)

        # Inner frame (holds buttons and gets centered)
        button_frame = tk.Frame(outer_frame, bg=BG_SECTION)
        button_frame.pack(fill='x')


        tk.Button(button_frame, text="Add Song", width=15, bg='#27ae60', fg='white',  font=("Arial", 10, "bold"),
                  command=self.add_song).pack(side='left', padx=5, fill='x', expand=True)


        self.update_btn = tk.Button(
            button_frame,
            text="Update Song",
            width=15,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold"),
            command=self.update_song,
            state="disabled"
        )
        self.update_btn.pack(side='left', padx=5, fill='x', expand=True)


        self.delete_btn = tk.Button(
            button_frame,
            text="Delete Song",
            width=15,
            bg='#e74c3c',
            fg='white',
            font=("Arial", 10, "bold"),
            command=self.delete_song,
            state="disabled"
        )
        self.delete_btn.pack(side='left', padx=5, fill='x', expand=True)


        tk.Button(button_frame, text="View All", width=15, bg='#f39c12', fg='white', font=("Arial", 10, "bold"),
                  command=self.view_all_songs).pack(side='left', padx=5, fill='x', expand=True)

                  

    def create_treeview_section(self):
        frame = tk.Frame(self.root)
        frame.pack(fill='both', expand=True, padx=30, pady=15)

        self.tree = ttk.Treeview(
            frame,
            columns=("ID", "Rank", "Title", "Artist", "Genre", "Rating", "Date Added"),
            show="headings"
        )

        for col in ("ID", "Rank", "Title", "Artist", "Genre", "Rating", "Date Added"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center')

        self.tree.column("Rank", width=60)
        self.tree.column("Title", width=280, anchor="w")
        self.tree.column("Artist", width=200, anchor="w")
        self.tree.column("Genre", width=140)
        self.tree.column("Rating", width=100)
        self.tree.column("Date Added", width=120)

        
        
        self.tree.column("ID", width=0, stretch=False)
        self.tree.heading("ID", text="")

        self.tree.pack(fill='both', expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def create_status_bar(self):
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            anchor='w',
            bg=BG_STATUS,
            height=2
        )
        self.status_label.pack(fill='x', side='bottom')

    # ---------------- FUNCTIONS ----------------
    def clear_entries(self):
        self.song_title_entry.delete(0, tk.END)
        self.artist_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.search_entry.delete(0, tk.END)
        
        self.rating_var.set(1)
        for i, lbl in enumerate(self.star_labels, start=1):
            lbl.config(text="★" if i == 1 else "☆")

        
        self.selected_song_id = None
        
        self.update_btn.config(state="disabled")
        self.delete_btn.config(state="disabled")


    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")

            # DO NOT clear selected_song_id
            self.selected_song_id = values[0]

            # Clear only the entry fields
            self.song_title_entry.delete(0, tk.END)
            self.artist_entry.delete(0, tk.END)
            self.genre_entry.delete(0, tk.END)

            # Refill fields
            self.song_title_entry.insert(0, values[2])
            self.artist_entry.insert(0, values[3])
            self.genre_entry.insert(0, values[4])
            
            self.update_btn.config(state="normal")
            self.delete_btn.config(state="normal")
            
            #Stars to numbers
            stars = values[5]
            numeric_rating = len(stars)
            self.rating_var.set(numeric_rating)
            for i, lbl in enumerate(self.star_labels, start=1):
                lbl.config(text="★" if i <= numeric_rating else "☆")





    def rating_to_stars(self, rating):
        """Convert numeric rating (1-5) to stars."""
        return "☆" * int(rating)


    
    def add_song(self):
        song_title = self.song_title_entry.get().strip()
        artist = self.artist_entry.get().strip()
        genre = self.genre_entry.get().strip()
        rating = int(self.rating_var.get())
        date_added = datetime.now().strftime("%Y-%m-%d")

        if not all([song_title, artist, genre, rating,  date_added]):
            messagebox.showwarning("Error", "All fields are required")
            return

        self.cursor.execute(
            "INSERT INTO songs (song_title, artist, genre, rating, date_added) VALUES (?, ?, ?, ?, ?)",
            (song_title, artist, genre, rating, date_added)
        )
        self.conn.commit()
        self.clear_entries()
        self.view_all_songs()

    def update_song(self):
        if not self.selected_song_id:
            messagebox.showwarning("Error", "Select a song first")
            return

        self.cursor.execute(
            """UPDATE songs
               SET song_title=?, artist=?, genre=?, rating=?
               WHERE song_id=?""",
            (
                self.song_title_entry.get(),
                self.artist_entry.get(),
                self.genre_entry.get(),
                int(self.rating_var.get()),
                self.selected_song_id
            )
        )
        self.conn.commit()
        self.clear_entries()
        self.view_all_songs()

    def delete_song(self):
        if not self.selected_song_id:
            return

        self.cursor.execute(
            "DELETE FROM songs WHERE song_id=?",
            (self.selected_song_id,)
        )
        self.conn.commit()
        self.clear_entries()
        self.view_all_songs()

    def view_all_songs(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.cursor.execute("""
        SELECT song_id, song_title, artist, genre, rating, date_added
        FROM songs
        ORDER BY rating DESC, song_title ASC
        """)
        rows = self.cursor.fetchall()

        rank = 1
        for row in rows:
            self.tree.insert("", "end", values=(
                row["song_id"],
                rank,
                row["song_title"],
                row["artist"],
                row["genre"],
                self.rating_to_stars(row["rating"]),
                row["date_added"]
            ))
            rank += 1

        self.status_label.config(text=f"Song Chart | Total Songs: {len(rows)}")



def main():
    root = tk.Tk()
    SongChartSystem(root)
    root.mainloop()


if __name__ == "__main__":
    main()

