GENRES = ("Fiction", "Science", "History", "Technology", "Biography")


class Library:
    def __init__(self):
        self._books = {}
        self._borrowed = set()
        self._next_number = 1

    def add_book(self, title, author, genre):
        title, author = title.strip(), author.strip()
        if not title or not author:
            raise ValueError("Title and author are required.")
        if genre not in GENRES:
            raise ValueError("Please select a genre.")

        book_id = f"B{self._next_number:03d}"
        self._next_number += 1
        self._books[book_id] = {"id": book_id, "title": title, "author": author, "genre": genre}

    def remove_book(self, book_id):
        if book_id in self._borrowed:
            raise ValueError("Return the book before removing it.")
        del self._books[book_id]

    def borrow(self, book_id):
        if book_id in self._borrowed:
            raise ValueError("This book is already borrowed.")
        self._borrowed.add(book_id)

    def return_book(self, book_id):
        if book_id not in self._borrowed:
            raise ValueError("This book has not been borrowed.")
        self._borrowed.remove(book_id)

    def is_borrowed(self, book_id):
        return book_id in self._borrowed

    def search(self, query=""):
        query = query.strip().lower()
        matches = [
            book for book in self._books.values()
            if query in f"{book['title']} {book['author']} {book['genre']}".lower()
        ]
        return sorted(matches, key=lambda book: book["title"].lower())

    def genre_counts(self):
        return {
            genre: sum(1 for book in self._books.values() if book["genre"] == genre)
            for genre in GENRES
        }

    def total_books(self):
        return len(self._books)

    def borrowed_count(self):
        return len(self._borrowed)