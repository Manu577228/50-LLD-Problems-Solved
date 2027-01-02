import runpy
import unittest
from pathlib import Path

Library = runpy.run_path(Path(__file__).with_name("12.DesignLibraryManagementSystem.py"))["Library"]


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.library = Library()
        self.library.add_book(1, "Clean Code", "Robert Martin")
        self.library.register_user(1, "Alice")

    def test_blank_fields_leave_existing_records_unchanged(self):
        books = self.library.books.copy()
        users = self.library.users.copy()
        for blank in ("", "   ", "\t\n"):
            for title, author in ((blank, "Jane Austen"), ("Emma", blank)):
                with self.subTest(title=title, author=author):
                    self.library.add_book(2, title, author)
                    self.assertEqual(self.library.books, books)
            with self.subTest(name=blank):
                self.library.register_user(2, blank)
                self.assertEqual(self.library.users, users)

    def test_valid_values_are_preserved(self):
        self.library.add_book(2, " Emma ", "Jane Austen")
        self.library.register_user(2, " Bob ")
        self.assertEqual(self.library.books[2].title, " Emma ")
        self.assertEqual(self.library.books[2].author, "Jane Austen")
        self.assertEqual(self.library.users[2].name, " Bob ")
