# Library Book Manager

A small desktop app for managing a library's books: add new books, search the catalogue, and track which ones are borrowed. It is built with Python and Tkinter and uses all four core data structures.

## Features

- Add books with title, author and genre
- Search by title, author or genre
- Borrow and return books, with borrowed books highlighted in the table
- Remove books from the catalogue
- Live summary of total, available and borrowed books, plus a count per genre

## Project Structure

| File | Purpose |
|------|---------|
| `library.py` | Book records and library rules (no GUI code) |
| `app.py` | Tkinter interface that uses `Library` |

## How to Run

```powershell
python app.py
```

Both files must stay in the same folder.

## Why Each Data Structure Was Chosen

### Dictionary: the book catalogue

Books are stored as `{book_id: {"id", "title", "author", "genre"}}`.

- Borrowing, returning or removing a book starts from its ID, and a dictionary finds it directly without scanning the whole catalogue.
- Each book is also a dictionary, so fields are read by name (`book["author"]`) instead of by position.
- `genre_counts()` returns a dictionary too, since a genre-to-count mapping is exactly what the summary bar needs.

### Set: borrowed books

The IDs of borrowed books are kept in a set.

- A book is either borrowed or not, so only membership matters and order does not.
- `book_id in borrowed` is a fast check, and `add` and `remove` are quick as well.
- A set cannot contain the same ID twice, so a book can never be marked as borrowed two times.
- The borrowed count is simply `len(borrowed)`.

### Tuple: genres

`GENRES` is a tuple.

- The list of genres is fixed and should not change while the app runs, and a tuple cannot be modified by accident.
- It is used both to fill the genre dropdown and to validate a new book.

### List: search results

`search()` builds a list of matching books and sorts it by title.

- The table needs an ordered sequence, and a list works well with list comprehensions and `sorted()`.
- The result is rebuilt for every search, so it does not need to be stored anywhere.

## Summary

| Structure | Used for | Key reason |
|-----------|----------|------------|
| `dict` | Book catalogue, genre counts | Direct lookup by ID, named fields |
| `set` | Borrowed book IDs | Fast membership check, no duplicates |
| `tuple` | Genres | Fixed values that never change |
| `list` | Sorted search results | Ordered sequence for display |

## Notes

Data is kept in memory, so the catalogue is empty each time the app starts.