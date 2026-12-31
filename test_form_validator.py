
import importlib.util
import unittest
from pathlib import Path


# Load the numbered Python file by path
path = Path(__file__).with_name("21.DesignAFormValidatorUtility.py")
spec = importlib.util.spec_from_file_location("form_validator", path)
form_validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(form_validator)


class EmailValidatorTests(unittest.TestCase):

    def test_valid_email_formats(self):
        valid_emails = [
            "user@example.com",
            "user.name@example.com",
            "user_name@example.com",
            "user-name@example.com",
        ]

        for email in valid_emails:
            with self.subTest(email=email):
                self.assertIs(form_validator.email_validator(email), True)

    def test_rejects_leading_dot(self):
        self.assertIsNot(
            form_validator.email_validator(".user@example.com"), True
        )

    def test_rejects_trailing_dot(self):
        self.assertIsNot(
            form_validator.email_validator("user.@example.com"), True
        )

    def test_rejects_consecutive_dots(self):
        self.assertIsNot(
            form_validator.email_validator("user..name@example.com"), True
        )


if __name__ == "__main__":
    unittest.main()
