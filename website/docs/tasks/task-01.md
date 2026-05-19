---
sidebar_position: 1
---

# Task 1

The first task extends the previous CLI assistant and adds saved state restoration through pickle so the address book survives between runs.

## Requirements covered

- base `Field` model for record values
- required `Name` field
- `Phone` validation with exactly 10 digits
- `Birthday` validation with `DD.MM.YYYY`
- `Record` methods for adding, removing, editing, and finding phones
- `Record` support for one optional birthday
- `AddressBook` methods for adding, finding, deleting, and collecting upcoming birthdays
- assistant parser and command handlers carried over from Homework 07
- new commands for `add-birthday`, `show-birthday`, and `birthdays`
- `save_data()` and `load_data()` helpers using pickle
- automatic save on exit and restore on startup

## Example

```text
hello
add Bob 0501234567
add Bob 5555555555
add-birthday Bob 17.05.1990
show-birthday Bob
phone Bob
change Bob 0501234567 1112223333
birthdays
all
exit
```

For the generated Python API reference, open [API Reference](/python-api).
