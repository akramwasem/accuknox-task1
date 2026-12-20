import requests
import sqlite3

# 1. Fetch book data from the Open Library API
def fetch_books(query="python", limit=10):
    url = f"https://openlibrary.org/search.json?q={query}&limit={limit}"
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("docs", [])
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}")
        return []

# 2. Initialize the SQLite database and create the table
def init_db(db_name="books.db"):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            publication_year INTEGER
        )
    """)
    conn.commit()
    return conn

# 3. Insert fetched books into SQLite
def save_books(conn, books):
    cursor = conn.cursor()
    for book in books:
        title = book.get("title", "Unknown Title")
        # author_name is usually a list; take the first author or fallback
        authors = book.get("author_name", ["Unknown Author"])
        author = authors[0] if authors else "Unknown Author"
        pub_year = book.get("first_publish_year", None)

        cursor.execute("""
            INSERT INTO books (title, author, publication_year)
            VALUES (?, ?, ?)
        """, (title, author, pub_year))
    conn.commit()

# 4. Query and display all rows from the database
def display_books(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, author, publication_year FROM books")
    rows = cursor.fetchall()

    print("\n--- Books Stored in SQLite (books.db) ---")
    print(f"{'ID':<5} | {'Title':<40} | {'Author':<25} | {'Year'}")
    print("-" * 85)
    for row in rows:
        book_id, title, author, year = row
        # Truncate long titles/authors purely for cleaner terminal display
        title_display = (title[:37] + "...") if title and len(title) > 40 else (title or "N/A")
        author_display = (author[:22] + "...") if author and len(author) > 25 else (author or "N/A")
        year_display = str(year) if year else "N/A"
        print(f"{book_id:<5} | {title_display:<40} | {author_display:<25} | {year_display}")

def main():
    print("Fetching books from Open Library API...")
    books = fetch_books(query="cybersecurity", limit=3)
    
    if not books:
        print("No books retrieved. Exiting.")
        return

    print(f"Retrieved {len(books)} books. Saving to books.db...")
    conn = init_db("books.db")
    save_books(conn, books)
    display_books(conn)
    conn.close()

if __name__ == "__main__":
    main()