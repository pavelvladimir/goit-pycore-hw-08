# goit-pycore-hw-08

This repository is set up for `uv` and organized so each homework assignment can live in its own module. It also includes a documentation stack based on `pnpm`, Docusaurus, and Sphinx-generated API pages.

## Project Structure

```text
goit-pycore-hw-08/
├── main.py
├── pyproject.toml
├── package.json
├── pnpm-lock.yaml
├── pnpm-workspace.yaml
├── README.md
├── .gitignore
├── uv.lock
├── goit_pycore_hw_08/
│   ├── __init__.py
│   └── task_01.py
├── sphinx/
│   ├── conf.py
│   ├── index.rst
│   └── api.rst
├── tests/
│   └── test_task_01.py
└── website/
    ├── docs/
    ├── src/
    ├── docusaurus.config.js
    ├── package.json
    └── sidebars.js
```

## Task 1

The module [goit_pycore_hw_08/task_01.py](goit_pycore_hw_08/task_01.py) continues the CLI assistant from Homework 07 and adds persistence for the address book through `pickle`.

It:

- defines the base `Field` model
- stores required contact names in `Name`
- validates 10-digit phone numbers in `Phone`
- validates birthdays in `DD.MM.YYYY` format through `Birthday`
- stores phones in `Record`
- stores one optional birthday per contact in `Record`
- manages records by contact name in `AddressBook`
- returns upcoming birthday congratulations for the next 7 days through `AddressBook`
- supports phone add, remove, edit, search, and birthday operations
- keeps the assistant parser and command handlers from Homework 07
- adds the `add-birthday`, `show-birthday`, and `birthdays` bot commands
- saves the full `AddressBook` to `addressbook.pkl` on exit
- restores the saved `AddressBook` from disk on the next start

## Run

Run the CLI with:

```bash
uv run python main.py
```

The CLI starts the assistant bot, restores saved data from `addressbook.pkl`, and saves the current address book back to disk when you exit.

Example flow for Task 1:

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

The persistence helpers are also available directly:

```python
from goit_pycore_hw_08.task_01 import load_data, save_data
```

## Tests

Run the test suite with:

```bash
uv run python -m unittest discover -s tests -q
```

## Documentation

The documentation setup uses:

- `pnpm` for the Docusaurus site in `website/`
- `uv` for Python tooling
- `Sphinx` to generate API reference from Python docstrings

Install dependencies:

```bash
pnpm install
uv sync --group docs
```

Start the docs site locally:

```bash
pnpm docs:start
```

Build the static docs output:

```bash
pnpm docs:build
```
