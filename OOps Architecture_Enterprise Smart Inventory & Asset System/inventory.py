from models import Book, DigitalMedia, LibraryItem, Magazine


class InventoryManager:
    def __init__(self):
        self._items = {}

    def add_item(self, item):
        if not isinstance(item, LibraryItem):
            raise TypeError("Only LibraryItem instances can be added.")
        if item.item_id in self._items:
            raise ValueError(f"Duplicate item ID: {item.item_id}")
        self._items[item.item_id] = item

    def checkout_item(self, item_id):
        item = self._get_item(item_id)
        item.checkout()
        return item

    def return_item(self, item_id, days_overdue=0):
        item = self._get_item(item_id)
        if not item.is_checked_out:
            raise ValueError(f"{item.title} is not checked out.")
        fee = item.calculate_fee(days_overdue=days_overdue)
        item.is_checked_out = False
        item.borrow_date = None
        return fee

    def _get_item(self, item_id):
        if item_id not in self._items:
            raise KeyError(f"Item not found: {item_id}")
        return self._items[item_id]

    def total_catalog_value(self):
        return round(sum(item.price for item in self._items.values()), 2)

    def generate_audit_report(self):
        header = f"{'ID':<8} {'Type':<14} {'Title':<28} {'Status':<13} {'Value':>8}"
        line = "-" * len(header)
        rows = [header, line]

        for item in self._items.values():
            item_type = item.__class__.__name__
            status = "Checked Out" if item.is_checked_out else "Available"
            title = item.title[:27]
            rows.append(f"{item.item_id:<8} {item_type:<14} {title:<28} {status:<13} {item.price:>8.2f}")

        rows.append(line)
        rows.append(f"Total Items: {len(self._items)} | Total Value: Rs.{self.total_catalog_value():.2f}")
        return "\n".join(rows)

    def __len__(self):
        return len(self._items)


def main():
    manager = InventoryManager()

    book = Book("B101", "Clean Python", "Author A", pages=320, price=599)
    mag = Magazine("M201", "Tech Monthly", issue_number="Dec-2026", price=150)
    media = DigitalMedia("D301", "OOP Lecture Pack", file_size_mb=450, price=999)

    manager.add_item(book)
    manager.add_item(mag)
    manager.add_item(media)

    manager.checkout_item("B101")
    manager.checkout_item("D301")

    print(manager.generate_audit_report())
    print("\nMetadata checks:")
    for item in (book, mag, media):
        print("-", item.display_metadata())

    overdue_fee = manager.return_item("B101", days_overdue=2)
    print(f"\nReturned B101 | Overdue fee: Rs.{overdue_fee:.2f}")
    print("Same ID check (B101 == B101):", book == Book("B101", "Copy", "X", 10, 100))
    print("Book length (pages):", len(book))


if __name__ == "__main__":
    main()