from week2.library.database import DatabaseConnection
from week2.library.observers import ConsoleNotifier
from week2.library.service import LibraryService


def main():
    database = DatabaseConnection().connect()
    service = LibraryService(database)
    service.notifications.subscribe(ConsoleNotifier())

    while True:
        print("\n=== Library Management ===")
        print("1. Add book")
        print("2. List books")
        print("3. Update book")
        print("4. Mark book available")
        print("5. Mark book unavailable")
        print("6. Delete book")
        print("7. Exit")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                title = input("Title: ")
                author = input("Author: ")
                kind = input("Type (printed/ebook): ").strip().lower() or "printed"
                book = service.add_book(title, author, kind)
                print(f"Book added. ID: {book.identifier}")
            elif choice == "2":
                books = service.list_books()
                if not books:
                    print("No books in the library yet.")
                for book in books:
                    status = "Available" if book["available"] else "Unavailable"
                    print(f'{book["identifier"]} | {book["title"]} | {book["author"]} | {book["book_type"]} | {status}')
            elif choice == "3":
                identifier = input("Book ID: ").strip()
                current = service.get_book(identifier)
                title = input(f'Title [{current["title"]}]: ').strip() or None
                author = input(f'Author [{current["author"]}]: ').strip() or None
                kind = input(f'Type [{current["book_type"]}]: ').strip() or None
                service.update_book(identifier, title, author, kind)
                print("Book updated.")
            elif choice in {"4", "5"}:
                identifier = input("Book ID: ").strip()
                service.set_availability(identifier, choice == "4")
            elif choice == "6":
                removed = service.delete_book(input("Book ID: ").strip())
                print(f'Removed "{removed["title"]}".')
            elif choice == "7":
                break
            else:
                print("Choose a number from 1 to 7.")
        except (ValueError, TypeError) as error:
            print(f"Could not complete that action: {error}")

    DatabaseConnection().close()
    print("Goodbye.")


if __name__ == "__main__":
    main()
