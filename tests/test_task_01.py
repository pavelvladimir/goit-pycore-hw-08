import unittest
from datetime import date
from io import StringIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from goit_pycore_hw_08 import AddressBook, Birthday, Name, Phone, Record
from goit_pycore_hw_08.task_01 import (
    DEFAULT_STORAGE_FILE,
    add_birthday,
    add_contact,
    birthdays,
    change_contact,
    load_data,
    main,
    parse_input,
    save_data,
    show_all,
    show_birthday,
    show_phone,
)


class AddressBookModelTests(unittest.TestCase):
    def test_name_rejects_empty_value(self):
        with self.assertRaises(ValueError):
            Name("   ")

    def test_phone_rejects_invalid_format(self):
        with self.assertRaises(ValueError):
            Phone("12345")

    def test_birthday_rejects_invalid_format(self):
        with self.assertRaises(ValueError):
            Birthday("1990-05-15")

    def test_record_adds_and_finds_phone(self):
        record = Record("John")
        record.add_phone("1234567890")

        found_phone = record.find_phone("1234567890")

        self.assertIsNotNone(found_phone)
        self.assertEqual(found_phone.value, "1234567890")

    def test_record_removes_phone(self):
        record = Record("John")
        record.add_phone("1234567890")
        record.remove_phone("1234567890")

        self.assertEqual(record.phones, [])

    def test_record_edits_existing_phone(self):
        record = Record("John")
        record.add_phone("1234567890")
        record.edit_phone("1234567890", "1112223333")

        self.assertEqual(record.phones[0].value, "1112223333")

    def test_record_adds_birthday(self):
        record = Record("John")
        record.add_birthday("15.05.1990")

        self.assertEqual(str(record.birthday), "15.05.1990")

    def test_record_edit_raises_error_for_unknown_phone(self):
        record = Record("John")

        with self.assertRaises(ValueError):
            record.edit_phone("1234567890", "1112223333")

    def test_address_book_adds_and_finds_record(self):
        book = AddressBook()
        record = Record("Jane")
        record.add_phone("9876543210")
        book.add_record(record)

        found_record = book.find("Jane")

        self.assertIs(found_record, record)

    def test_address_book_deletes_record(self):
        book = AddressBook()
        record = Record("Jane")
        book.add_record(record)
        book.delete("Jane")

        self.assertIsNone(book.find("Jane"))

    def test_address_book_returns_upcoming_birthdays(self):
        book = AddressBook()

        john = Record("John")
        john.add_phone("1234567890")
        john.add_birthday("17.05.1990")
        book.add_record(john)

        jane = Record("Jane")
        jane.add_phone("9876543210")
        jane.add_birthday("18.05.1990")
        book.add_record(jane)

        with patch("goit_pycore_hw_08.task_01._today", return_value=date(2026, 5, 15)):
            result = book.get_upcoming_birthdays()

        self.assertEqual(
            result,
            [
                {"name": "John", "congratulation_date": "18.05.2026"},
                {"name": "Jane", "congratulation_date": "18.05.2026"},
            ],
        )

    def test_parse_input_normalizes_command(self):
        command, args = parse_input("AdD John 1234567890")

        self.assertEqual(command, "add")
        self.assertEqual(args, ["John", "1234567890"])

    def test_add_contact_creates_record_in_address_book(self):
        book = AddressBook()

        result = add_contact(["John", "1234567890"], book)

        self.assertEqual(result, "Contact added.")
        self.assertEqual(show_phone(["John"], book), "1234567890")

    def test_add_contact_appends_phone_to_existing_record(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)

        result = add_contact(["John", "5555555555"], book)

        self.assertEqual(result, "Contact updated.")
        self.assertEqual(show_phone(["John"], book), "1234567890; 5555555555")

    def test_change_contact_updates_existing_phone(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)

        result = change_contact(["John", "1234567890", "1112223333"], book)

        self.assertEqual(result, "Contact updated.")
        self.assertEqual(show_phone(["John"], book), "1112223333")

    def test_show_all_formats_saved_contacts(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)
        add_contact(["Jane", "9876543210"], book)

        result = show_all(book)

        self.assertEqual(result, "Jane: 9876543210\nJohn: 1234567890")

    def test_add_birthday_to_existing_contact(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)

        result = add_birthday(["John", "15.05.1990"], book)

        self.assertEqual(result, "Birthday added.")
        self.assertEqual(show_birthday(["John"], book), "15.05.1990")

    def test_show_birthday_returns_message_when_missing(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)

        result = show_birthday(["John"], book)

        self.assertEqual(result, "Birthday not set.")

    def test_birthdays_formats_upcoming_birthdays(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)
        add_birthday(["John", "17.05.1990"], book)

        with patch("goit_pycore_hw_08.task_01._today", return_value=date(2026, 5, 15)):
            result = birthdays([], book)

        self.assertEqual(result, "John: 18.05.2026")

    def test_add_birthday_validates_date_format(self):
        book = AddressBook()
        add_contact(["John", "1234567890"], book)

        result = add_birthday(["John", "1990-05-15"], book)

        self.assertEqual(result, "Invalid date format. Use DD.MM.YYYY")

    def test_main_runs_conversation_with_address_book_storage(self):
        with TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/{DEFAULT_STORAGE_FILE}"
            user_inputs = [
                "hello",
                "add Bob 0501234567",
                "add Bob 5555555555",
                "add-birthday Bob 17.05.1990",
                "show-birthday Bob",
                "phone Bob",
                "change Bob 0501234567 1112223333",
                "all",
                "exit",
            ]

            with patch("builtins.input", side_effect=user_inputs), patch(
                "sys.stdout", new_callable=StringIO
            ) as output:
                main(filename)

            printed = output.getvalue()

        self.assertIn("Welcome to the assistant bot!", printed)
        self.assertIn("How can I help you?", printed)
        self.assertIn("Contact added.", printed)
        self.assertIn("Birthday added.", printed)
        self.assertIn("17.05.1990", printed)
        self.assertIn("0501234567; 5555555555", printed)
        self.assertIn("Contact updated.", printed)
        self.assertIn("Bob: 1112223333; 5555555555; birthday: 17.05.1990", printed)
        self.assertIn("Good bye!", printed)

    def test_load_data_returns_empty_address_book_when_file_is_missing(self):
        with TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/{DEFAULT_STORAGE_FILE}"

            book = load_data(filename)

        self.assertIsInstance(book, AddressBook)
        self.assertEqual(book.data, {})

    def test_save_and_load_data_roundtrip(self):
        with TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/{DEFAULT_STORAGE_FILE}"
            book = AddressBook()
            add_contact(["John", "1234567890"], book)
            add_contact(["John", "5555555555"], book)
            add_birthday(["John", "15.05.1990"], book)

            save_data(book, filename)
            loaded_book = load_data(filename)

        self.assertEqual(show_phone(["John"], loaded_book), "1234567890; 5555555555")
        self.assertEqual(show_birthday(["John"], loaded_book), "15.05.1990")

    def test_main_saves_data_on_exit(self):
        with TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/{DEFAULT_STORAGE_FILE}"
            user_inputs = [
                "add Bob 0501234567",
                "add-birthday Bob 17.05.1990",
                "exit",
            ]

            with patch("builtins.input", side_effect=user_inputs), patch(
                "sys.stdout", new_callable=StringIO
            ):
                main(filename)

            loaded_book = load_data(filename)

        self.assertEqual(show_phone(["Bob"], loaded_book), "0501234567")
        self.assertEqual(show_birthday(["Bob"], loaded_book), "17.05.1990")

    def test_main_loads_existing_data_on_start(self):
        with TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/{DEFAULT_STORAGE_FILE}"
            book = AddressBook()
            add_contact(["Bob", "0501234567"], book)
            add_birthday(["Bob", "17.05.1990"], book)
            save_data(book, filename)

            with patch("builtins.input", side_effect=["phone Bob", "show-birthday Bob", "exit"]), patch(
                "sys.stdout", new_callable=StringIO
            ) as output:
                main(filename)

        printed = output.getvalue()

        self.assertIn("0501234567", printed)
        self.assertIn("17.05.1990", printed)


if __name__ == "__main__":
    unittest.main()
