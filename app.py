from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-this"  # needed for flash messages

DB_PATH = os.path.join(os.path.dirname(__file__), "library.db")


def get_db_connection():
    """Open a connection to the SQLite database and let us access
    columns by name (like a dictionary) instead of just by index."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the tables if they don't already exist. Runs once at startup."""
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 1,
            cover_url TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            joined_date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------- Home ----------

@app.route("/")
def home():
    return render_template("home.html")


# ---------- BOOKS: Create + Read ----------

@app.route("/books")
def list_books():
    search = request.args.get("search", "").strip()
    conn = get_db_connection()
    if search:
        query = "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY id DESC"
        like_term = f"%{search}%"
        books = conn.execute(query, (like_term, like_term)).fetchall()
    else:
        books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("books_list.html", books=books, search=search)


@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        isbn = request.form.get("isbn", "").strip()
        category = request.form.get("category", "").strip()
        quantity = request.form.get("quantity", "1").strip()
        cover_url = request.form.get("cover_url", "").strip()

        if not title or not author:
            flash("Title and Author are required.", "error")
            return render_template("book_form.html", book=None)

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO books (title, author, isbn, category, quantity, cover_url) VALUES (?, ?, ?, ?, ?, ?)",
            (title, author, isbn, category, int(quantity or 1), cover_url),
        )
        conn.commit()
        conn.close()
        flash(f'Book "{title}" added successfully.', "success")
        return redirect(url_for("list_books"))

    # GET request: just show the empty form
    return render_template("book_form.html", book=None)


# ---------- BOOKS: Update ----------

@app.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    if book is None:
        conn.close()
        flash("Book not found.", "error")
        return redirect(url_for("list_books"))

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        isbn = request.form.get("isbn", "").strip()
        category = request.form.get("category", "").strip()
        quantity = request.form.get("quantity", "1").strip()
        cover_url = request.form.get("cover_url", "").strip()

        conn.execute(
            "UPDATE books SET title = ?, author = ?, isbn = ?, category = ?, quantity = ?, cover_url = ? WHERE id = ?",
            (title, author, isbn, category, int(quantity or 1), cover_url, book_id),
        )
        conn.commit()
        conn.close()
        flash(f'Book "{title}" updated successfully.', "success")
        return redirect(url_for("list_books"))

    conn.close()
    return render_template("book_form.html", book=book)


# ---------- BOOKS: Delete ----------

@app.route("/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    if book:
        flash(f'Book "{book["title"]}" deleted.', "success")
    return redirect(url_for("list_books"))


# ---------- MEMBERS: Create + Read ----------

@app.route("/members")
def list_members():
    conn = get_db_connection()
    members = conn.execute("SELECT * FROM members ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("members_list.html", members=members)


@app.route("/members/add", methods=["GET", "POST"])
def add_member():
    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        email = request.form["email"].strip()
        phone = request.form.get("phone", "").strip()
        joined_date = request.form["joined_date"].strip()

        if not full_name or not email or not joined_date:
            flash("Full name, email, and joined date are required.", "error")
            return render_template("member_form.html", member=None)

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO members (full_name, email, phone, joined_date) VALUES (?, ?, ?, ?)",
            (full_name, email, phone, joined_date),
        )
        conn.commit()
        conn.close()
        flash(f'Member "{full_name}" added successfully.', "success")
        return redirect(url_for("list_members"))

    return render_template("member_form.html", member=None)


# ---------- MEMBERS: Update ----------

@app.route("/members/edit/<int:member_id>", methods=["GET", "POST"])
def edit_member(member_id):
    conn = get_db_connection()
    member = conn.execute("SELECT * FROM members WHERE id = ?", (member_id,)).fetchone()

    if member is None:
        conn.close()
        flash("Member not found.", "error")
        return redirect(url_for("list_members"))

    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        email = request.form["email"].strip()
        phone = request.form.get("phone", "").strip()
        joined_date = request.form["joined_date"].strip()

        conn.execute(
            "UPDATE members SET full_name = ?, email = ?, phone = ?, joined_date = ? WHERE id = ?",
            (full_name, email, phone, joined_date, member_id),
        )
        conn.commit()
        conn.close()
        flash(f'Member "{full_name}" updated successfully.', "success")
        return redirect(url_for("list_members"))

    conn.close()
    return render_template("member_form.html", member=member)


# ---------- MEMBERS: Delete ----------

@app.route("/members/delete/<int:member_id>", methods=["POST"])
def delete_member(member_id):
    conn = get_db_connection()
    member = conn.execute("SELECT * FROM members WHERE id = ?", (member_id,)).fetchone()
    conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()
    if member:
        flash(f'Member "{member["full_name"]}" deleted.', "success")
    return redirect(url_for("list_members"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
