import sqlite3
from contextlib import closing

import requests


API_URL = "https://www.googleapis.com/books/v1/volumes"
DATABASE_FILE = "books.db"


def fetch_books(query):
    response = requests.get(
        API_URL,
        params={"q": query, "maxResults": 10},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()

    books = []
    for item in data.get("items", []):
        details = item.get("volumeInfo", {})
        title = details.get("title")
        if not title:
            continue

        # Some books have no author or publication date in the API response.
        authors = ", ".join(details.get("authors") or ["Unknown"])
        publication_date = details.get("publishedDate") or ""
        # Keep the year only when the date starts with four digits.
        publication_year = publication_date[:4] if publication_date[:4].isdigit() else None

        books.append((title, authors, publication_year))

    return books


def save_books(books):
    with closing(sqlite3.connect(DATABASE_FILE)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    publication_year TEXT
                )
                """
            )
            connection.executemany(
                """
                INSERT INTO books (title, author, publication_year)
                VALUES (?, ?, ?)
                """,
                books,
            )


def display_books():
    with closing(sqlite3.connect(DATABASE_FILE)) as connection:
        rows = connection.execute(
            "SELECT title, author, publication_year FROM books ORDER BY id"
        ).fetchall()

    if not rows:
        print("No books found.")
        return

    print("\nBooks saved in the database:")
    for title, author, year in rows:
        print(f"- {title} | {author} | {year or 'Year unknown'}")


def main():
    query = input("Enter a book title or topic to search: ").strip()
    if not query:
        print("Please enter a search term.")
        return

    try:
        print("Progress [1/3]: Searching Google Books...")
        books = fetch_books(query)
        if not books:
            print("No books found for that search.")
            return

        print(f"Progress [2/3]: Saving {len(books)} book(s) to the database...")
        save_books(books)
        print("Progress [3/3]: Loading saved books...")
        display_books()
        print("Progress complete.")
    except requests.RequestException as error:
        print(f"Could not retrieve books: {error}")
    except sqlite3.Error as error:
        print(f"Could not save or read the database: {error}")


if __name__ == "__main__":
    main()
