"""Assistant bot with birthdays and pickle-based persistence."""

from collections import UserDict
from datetime import datetime, timedelta
import pickle

DEFAULT_STORAGE_FILE = "addressbook.pkl"


def _today():
    return datetime.today().date()


class Field:
    """Base class for record fields."""

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    """Required contact name."""

    def __init__(self, value):
        name = str(value).strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        super().__init__(name)


class Phone(Field):
    """Phone number validated as exactly 10 digits."""

    def __init__(self, value):
        phone = str(value).strip()
        if not phone.isdigit() or len(phone) != 10:
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(phone)


class Birthday(Field):
    """Birthday stored as a date in DD.MM.YYYY format."""

    def __init__(self, value):
        try:
            birthday = datetime.strptime(str(value).strip(), "%d.%m.%Y").date()
        except ValueError as error:
            raise ValueError("Invalid date format. Use DD.MM.YYYY") from error
        super().__init__(birthday)

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    """Store a contact name, phone numbers, and an optional birthday."""

    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        found_phone = self.find_phone(phone)
        if found_phone is None:
            raise ValueError("Phone not found.")
        self.phones.remove(found_phone)

    def edit_phone(self, old_phone, new_phone):
        found_phone = self.find_phone(old_phone)
        if found_phone is None:
            raise ValueError("Phone not found.")
        found_phone.value = Phone(new_phone).value

    def find_phone(self, phone):
        for saved_phone in self.phones:
            if saved_phone.value == phone:
                return saved_phone
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = "; ".join(phone.value for phone in self.phones) or "no phones"
        birthday = f", birthday: {self.birthday}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones}{birthday}"


class AddressBook(UserDict):
    """Store and manage contact records by name."""

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)

    def get_upcoming_birthdays(self):
        today = _today()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday_this_year = _replace_year(record.birthday.value, today.year)
            if birthday_this_year < today:
                birthday_this_year = _replace_year(record.birthday.value, today.year + 1)

            days_until_birthday = (birthday_this_year - today).days
            if 0 <= days_until_birthday <= 7:
                congratulation_date = _shift_to_workday(birthday_this_year)
                upcoming_birthdays.append(
                    {
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y"),
                    }
                )

        return upcoming_birthdays


def _replace_year(birthday, year):
    try:
        return birthday.replace(year=year)
    except ValueError:
        return birthday.replace(year=year, day=28)


def _shift_to_workday(birthday_date):
    if birthday_date.weekday() == 5:
        return birthday_date + timedelta(days=2)
    if birthday_date.weekday() == 6:
        return birthday_date + timedelta(days=1)
    return birthday_date


def input_error(func):
    """Handle common user input errors in assistant commands."""

    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError as error:
            return error.args[0] if error.args else "Contact not found."
        except (ValueError, IndexError) as error:
            return str(error) if str(error) else "Invalid input."

    return inner


def parse_input(user_input):
    """Split raw user input into a lower-cased command and argument list."""

    parts = user_input.strip().split()
    if not parts:
        return "", []

    command = parts[0].lower()
    args = parts[1:]
    return command, args


def _format_phones(record):
    if not record.phones:
        return "no phones"
    return "; ".join(phone.value for phone in record.phones)


def _format_record(record):
    details = f"{record.name.value}: {_format_phones(record)}"
    if record.birthday:
        details = f"{details}; birthday: {record.birthday}"
    return details


@input_error
def add_contact(args, book):
    """Add a new contact or append a phone to an existing contact."""

    if len(args) < 2:
        raise ValueError("Give me name and phone please.")

    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."

    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."

    record.add_phone(phone)
    return message


@input_error
def change_contact(args, book):
    """Change a phone number for an existing contact."""

    if len(args) < 3:
        raise ValueError("Give me name, old phone, and new phone please.")

    name, old_phone, new_phone = args[:3]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")

    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args, book):
    """Show phone numbers stored for a contact."""

    if not args:
        raise IndexError("Enter user name.")

    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")

    return _format_phones(record)


@input_error
def show_all(book):
    """Return all saved contacts in a readable format."""

    if not book.data:
        return "No contacts saved."

    return "\n".join(_format_record(record) for _, record in sorted(book.data.items()))


@input_error
def add_birthday(args, book):
    """Add a birthday to an existing contact."""

    if len(args) < 2:
        raise ValueError("Give me name and birthday please.")

    name, birthday = args[:2]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")

    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args, book):
    """Show a contact birthday."""

    if not args:
        raise IndexError("Enter user name.")

    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    if record.birthday is None:
        raise ValueError("Birthday not set.")

    return str(record.birthday)


@input_error
def birthdays(args, book):
    """Show upcoming birthdays for the next 7 days."""

    upcoming_birthdays = book.get_upcoming_birthdays()
    if not upcoming_birthdays:
        return "No upcoming birthdays."

    return "\n".join(
        f"{item['name']}: {item['congratulation_date']}"
        for item in upcoming_birthdays
    )


def save_data(book, filename=DEFAULT_STORAGE_FILE):
    """Serialize the address book to disk using pickle."""

    with open(filename, "wb") as file:
        pickle.dump(book, file)


def load_data(filename=DEFAULT_STORAGE_FILE):
    """Load a previously saved address book or return an empty one."""

    try:
        with open(filename, "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return AddressBook()


def main(filename=DEFAULT_STORAGE_FILE):
    """Run the assistant bot using AddressBook as the storage model."""

    book = load_data(filename)
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book, filename)
            print("Good bye!")
            break
        if command == "hello":
            print("How can I help you?")
            continue
        if command == "add":
            print(add_contact(args, book))
            continue
        if command == "change":
            print(change_contact(args, book))
            continue
        if command == "phone":
            print(show_phone(args, book))
            continue
        if command == "all":
            print(show_all(book))
            continue
        if command == "add-birthday":
            print(add_birthday(args, book))
            continue
        if command == "show-birthday":
            print(show_birthday(args, book))
            continue
        if command == "birthdays":
            print(birthdays(args, book))
            continue

        print("Invalid command.")


if __name__ == "__main__":
    main()
