# Expense Tracker CLI

A simple command-line tool to track your daily spending. Built with Python and SQLite, with no external dependencies.

## Features
- Add, edit, delete and list expenses
- Filter by category or month
- Monthly summary with a percentage bar per category
- Export everything to CSV
- Input validation (positive amounts, valid dates)
- Unit tests with pytest

## Requirements
Python 3.8+

## Usage
```bash
python expense_tracker.py add 250 food -n "lunch with friends"
python expense_tracker.py add 1200 travel -d 2026-12-05
python expense_tracker.py list
python expense_tracker.py list -c food -m 2026-12
python expense_tracker.py edit 1 -a 300
python expense_tracker.py delete 2
python expense_tracker.py summary -m 2026-12
python expense_tracker.py export my_expenses.csv
```

## Example output
```
Summary for 2026-12
travel         1200.00   82.8%  ################
food            250.00   17.2%  ###
TOTAL          1450.00
```

## Run tests
```bash
pip install pytest
pytest
```

## How it works
Expenses are stored in a local SQLite database at `~/.expense_tracker.db`. The CLI is built with `argparse` subcommands, and each action (add, list, edit, delete, summary, export) is a separate function, which makes it easy to test.

## Future improvements
- Budget limits with alerts
- Charts using matplotlib
- Recurring expenses

## Author
Ashray - [GitHub](https://github.com/ashraybawork-lgtm) | [LinkedIn](https://www.linkedin.com/in/ashray-ba-2079b5388)
