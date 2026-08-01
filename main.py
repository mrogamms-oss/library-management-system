import json
import os
from datetime import datetime

FILE = "library_system_record.json"


# ================= DISPLAY HEADER ================= #
def print_header():
    display = "=" * 20
    print(display * 4)
    print(f"{display} Library Management System {display}")
    print(display * 4)

# ================= LOAD THE RECORDS =============== #
def load_records():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            data = json.load(f)
            data.setdefault("catalog", {})
            data.setdefault("next_id", 1)
            return data
    return {"catalog": {}, "next_id": 1}


# ============ SAVE RECORDS TO JSON =========#
def save_records(records):
    with open(FILE, "w") as f:
        json.dump(records, f, indent=4)


# ================= VALIDATION ================= #
def validate_year(year_str):
    """Return (True, year_int) if valid, otherwise (False, error_message)."""
    if not year_str.isdigit():
        return False, "Year must be a whole number (e.g. 1998)."
    year_int = int(year_str)
    current_year = datetime.now().year

    if year_int < 0 or year_int > current_year:
        return False, f"Year must be between 0 and {current_year}."

    return True, year_int


# ================ ADD BOOK ================= #
def add_book(records, title, author, year):
    if not title or not author:
        return "Sorry book can not be added without title and author name."

    is_valid, result = validate_year(year)
    if not is_valid:
        return f"Can't add book: {result}"

    # Book IDs are their own key now, so two books CAN share a title
    # without overwriting each other.
    book_id = str(records["next_id"])
    records["next_id"] += 1

    records["catalog"][book_id] = {
        "title": title,
        "author": author,
        "year": result,
        "status": "Available",
        "borrower": None,
    }

    save_records(records)
    date = datetime.now().strftime('%d-%m-%Y')

    return f"'{title}' by {author} added (ID: {book_id}) at {date} successfully."


# ================= REMOVE BOOK ================= #
def remove_book(records, book_id):
    """Remove a book by ID if it exists. Caller handles confirmation."""
    book = records["catalog"].get(book_id)
    if not book:
        return f"No book found with ID '{book_id}'."

    del records["catalog"][book_id]
    save_records(records)
    return f"'{book['title']}' (ID: {book_id}) removed successfully."


# ================= LIST BOOKS ================= #
def list_books(records, sort_by=None):
    """Print every book currently in the catalog, optionally sorted."""
    catalog = records["catalog"]
    if not catalog:
        print("Catalog is empty. No book stored!")
        return

    items = list(catalog.items())

    if sort_by == "title":
        items.sort(key=lambda kv: kv[1]["title"].lower())
    elif sort_by == "year":
        items.sort(key=lambda kv: kv[1]["year"])

    for book_id, info in items:
        status = info["status"]
        if status == "Borrowed" and info.get("borrower"):
            status = f"Borrowed by {info['borrower']}"
        print(f"- [ID {book_id}] {info['title']} by {info['author']} "
              f"({info['year']}) - {status}")


# ================= SEARCH BOOK ================= #
def search_book(records, title):
    """Look up books by title (case-insensitive, partial match)."""
    query = title.lower().strip()
    matches = [
        (book_id, info)
        for book_id, info in records["catalog"].items()
        if query in info["title"].lower()
    ]

    if not matches:
        return f"'{title}' not found."

    lines = []
    for book_id, info in matches:
        status = info["status"]
        if status == "Borrowed" and info.get("borrower"):
            status = f"Borrowed by {info['borrower']}"
        lines.append(f"[ID {book_id}] '{info['title']}' by {info['author']} "
                      f"({info['year']}) - {status}")

    return "\n".join(lines)


# ================= BORROW ================= #
def borrow_book(records, book_id, student_name):
    book = records["catalog"].get(book_id)
    if not book:
        return f"No book found with ID '{book_id}'."

    if book["status"] == "Borrowed":
        return f"'{book['title']}' is already borrowed by {book['borrower']}."

    if not student_name:
        return "Can't borrow book: student name is required."

    book["status"] = "Borrowed"
    book["borrower"] = student_name
    save_records(records)
    return f"'{book['title']}' (ID: {book_id}) borrowed by {student_name}."

# =============== RETURN ====================== #
def return_book(records, book_id):
    book = records["catalog"].get(book_id)
    if not book:
        return f"No book found with ID '{book_id}'."

    if book["status"] == "Available":
        return f"'{book['title']}' was not marked as borrowed."

    borrower = book["borrower"]
    book["status"] = "Available"
    book["borrower"] = None
    save_records(records)
    return f"'{book['title']}' (ID: {book_id}) returned by {borrower}."


# ================= TOTAL COUNT ================= #
def total_books(records):
    return len(records["catalog"])


# ================= MENU / MAIN LOOP ================= #
def main():
    print_header()
    records = load_records()   # load once at startup

    menu = """
1. Add Book.
2. Remove book.
3. List existing books.
4. Search Book.
5. Borrow book.
6. Return book.
7. Show total number of books.
8. Exit.
Choose an option: """

    while True:
        choice = input(menu).strip()

        if choice == "1":
            title = input("New book Title: ").strip()
            author = input("Author of the book: ").strip()
            year = input("Written Year: ").strip()
            print(add_book(records, title, author, year))

        elif choice == "2":
            book_id = input("Enter the book ID to remove: ").strip()
            book = records["catalog"].get(book_id)
            if not book:
                print(f"No book found with ID '{book_id}'.")
                continue

            confirm = input(
                f"Are you sure you want to delete '{book['title']}' "
                f"(ID: {book_id})? (y/n): "
            ).strip().lower()

            if confirm == "y":
                print(remove_book(records, book_id))
            else:
                print("Deletion cancelled.")

        elif choice == "3":
            sort_choice = input(
                "Sort by (t)itle, (y)ear, or press Enter for no sorting: "
            ).strip().lower()
            sort_by = {"t": "title", "y": "year"}.get(sort_choice)
            list_books(records, sort_by)

        elif choice == "4":
            title = input("Enter the book title to search it: ").strip()
            print(search_book(records, title))

        elif choice == "5":
            book_id = input("Enter the book ID to borrow: ").strip()
            student_name = input("Enter student name: ").strip()
            print(borrow_book(records, book_id, student_name))

        elif choice == "6":
            book_id = input("Enter the book ID to return: ").strip()
            print(return_book(records, book_id))

        elif choice == "7":
            print(f"Total books in catalog: {total_books(records)}")

        elif choice == "8":
            print("Thanks for Using, Goodbye!")
            break

        else:
            print("Invalid option, try again.")


# This guard means main() only runs when you execute this file
# directly (python main.py), not if you ever import it elsewhere.
if __name__ == "__main__":
    main()