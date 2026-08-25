# Library Management System

A simple Library Management System built with **Python (Flask)** and **SQLite**, demonstrating full CRUD (Create, Read, Update, Delete) functionality for two entities: **Books** and **Members**.

## Features

- Add, view, edit, and delete books (title, author, ISBN, category, quantity)
- Add, view, edit, and delete members (name, email, phone, joined date)
- Search books by title or author
- Simple, clean web interface

## Tech Stack

- **Backend:** Python 3, Flask
- **Database:** SQLite (via Python's built-in `sqlite3` module)
- **Frontend:** HTML, Jinja2 templates, CSS

## How to Run

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run the app:
   ```
   python app.py
   ```
3. Open your browser at `http://127.0.0.1:5000`

The database file (`library.db`) is created automatically on first run.

## Project Structure

```
library-management/
├── app.py                 # Flask app: routes and database logic
├── requirements.txt
├── templates/              # HTML pages (Jinja2)
│   ├── base.html
│   ├── home.html
│   ├── books_list.html
│   ├── book_form.html
│   ├── members_list.html
│   └── member_form.html
├── static/
│   └── style.css
└── library.db              # created automatically, not in git
```
