from abc import ABC, abstractmethod
from datetime import datetime


class LibraryItem(ABC):
    def __init__(self, item_id, title, price, borrow_days=7):
        self.item_id = item_id
        self.title = title
        self._price = 0.0
        self._borrow_date = None
        self.borrow_days = borrow_days
        self.price = price
        self.is_checked_out = False

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        amount = float(value)
        if amount < 0:
            raise ValueError("Price cannot be negative.")
        self._price = round(amount, 2)

    @property
    def borrow_date(self):
        return self._borrow_date

    @borrow_date.setter
    def borrow_date(self, value):
        if value is None:
            self._borrow_date = None
        elif isinstance(value, datetime):
            self._borrow_date = value
        else:
            raise TypeError("borrow_date must be a datetime object or None.")

    def checkout(self):
        if self.is_checked_out:
            raise ValueError(f"{self.title} is already checked out.")
        self.is_checked_out = True
        self.borrow_date = datetime.now()

    def return_item(self):
        if not self.is_checked_out:
            raise ValueError(f"{self.title} is not checked out.")
        fee = self.calculate_fee(days_overdue=0)
        self.is_checked_out = False
        self.borrow_date = None
        return fee

    @abstractmethod
    def calculate_fee(self, days_overdue=0):
        pass

    @abstractmethod
    def display_metadata(self):
        pass

    def __str__(self):
        status = "Checked Out" if self.is_checked_out else "Available"
        return f"[{self.item_id}] {self.title} ({status})"

    def __repr__(self):
        return (
            f"{self.__class__.__name__}("
            f"item_id={self.item_id!r}, title={self.title!r}, price={self.price!r})"
        )

    def __len__(self):
        return 1

    def __eq__(self, other):
        if not isinstance(other, LibraryItem):
            return NotImplemented
        return self.item_id == other.item_id


class Book(LibraryItem):
    def __init__(self, item_id, title, author, pages, price):
        super().__init__(item_id, title, price, borrow_days=14)
        self.author = author
        self.pages = max(1, int(pages))

    def calculate_fee(self, days_overdue=0):
        days = max(0, int(days_overdue))
        return round(days * 10.0, 2)

    def display_metadata(self):
        return f"Book | Author: {self.author} | Pages: {self.pages} | Price: Rs.{self.price:.2f}"

    def __len__(self):
        return self.pages


class Magazine(LibraryItem):
    def __init__(self, item_id, title, issue_number, price):
        super().__init__(item_id, title, price, borrow_days=5)
        self.issue_number = str(issue_number)

    def calculate_fee(self, days_overdue=0):
        days = max(0, int(days_overdue))
        return round(days * 5.0, 2)

    def display_metadata(self):
        return f"Magazine | Issue: {self.issue_number} | Price: Rs.{self.price:.2f}"


class DigitalMedia(LibraryItem):
    def __init__(self, item_id, title, file_size_mb, price):
        super().__init__(item_id, title, price, borrow_days=3)
        self.file_size_mb = max(1, int(file_size_mb))

    def calculate_fee(self, days_overdue=0):
        days = max(0, int(days_overdue))
        return round(days * 2.0, 2)

    def display_metadata(self):
        return f"DigitalMedia | Size: {self.file_size_mb} MB | Price: Rs.{self.price:.2f}"

    def __len__(self):
        return self.file_size_mb