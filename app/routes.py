
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.database import get_db_connection

main = Blueprint("main", __name__)


# 1. Display all students
@main.route("/")
def index():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("index.html", students=students)


# 2. Add a new student
@main.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]
        age = request.form["age"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO students (name, email, course, age) VALUES (%s, %s, %s, %s)",
            (name, email, course, age)
        )

        connection.commit()
        cursor.close()
        connection.close()

        flash("Student added successfully!")
        return redirect(url_for("main.index"))

    return render_template("add_student.html")


# 3. Edit student details
@main.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]
        age = request.form["age"]

        cursor.execute(
            """UPDATE students
               SET name=%s, email=%s, course=%s, age=%s
               WHERE id=%s""",
            (name, email, course, age, id)
        )

        connection.commit()
        cursor.close()
        connection.close()

        flash("Student updated successfully!")
        return redirect(url_for("main.index"))

    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        flash("Student not found!")
        return redirect(url_for("main.index"))

    return render_template("add_student.html", student=student)


# 4. Delete a student
@main.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    connection.commit()

    cursor.close()
    connection.close()

    flash("Student deleted successfully!")
    return redirect(url_for("main.index"))
