
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.database import get_db_connection

main = Blueprint("main", __name__)


# 1. Display all students and dashboard statistics
@main.route("/")
def index():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Fetch all student records
    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    # Calculate total students
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cursor.fetchone()["total"]

    # Calculate different courses
    cursor.execute(
        "SELECT COUNT(DISTINCT course) AS total_courses FROM students"
    )
    total_courses = cursor.fetchone()["total_courses"]

    # Calculate average student age
    cursor.execute("SELECT AVG(age) AS average_age FROM students")
    average_age = cursor.fetchone()["average_age"]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        total_courses=total_courses,
        average_age=round(float(average_age), 1) if average_age is not None else 0
    )


# 2. Add a new student
@main.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        course = request.form["course"].strip()
        age = request.form["age"].strip()

        # Basic validation
        if not name or not email or not course or not age:
            flash("All fields are required!")
            return redirect(url_for("main.add_student"))

        try:
            age = int(age)

            if age <= 0 or age > 120:
                flash("Please enter a valid age!")
                return redirect(url_for("main.add_student"))

        except ValueError:
            flash("Age must be a valid number!")
            return redirect(url_for("main.add_student"))

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO students (name, email, course, age)
            VALUES (%s, %s, %s, %s)
            """,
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

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        course = request.form["course"].strip()
        age = request.form["age"].strip()

        if not name or not email or not course or not age:
            cursor.close()
            connection.close()
            flash("All fields are required!")
            return redirect(url_for("main.edit_student", id=id))

        try:
            age = int(age)

            if age <= 0 or age > 120:
                cursor.close()
                connection.close()
                flash("Please enter a valid age!")
                return redirect(url_for("main.edit_student", id=id))

        except ValueError:
            cursor.close()
            connection.close()
            flash("Age must be a valid number!")
            return redirect(url_for("main.edit_student", id=id))

        cursor.execute(
            """
            UPDATE students
            SET name=%s, email=%s, course=%s, age=%s
            WHERE id=%s
            """,
            (name, email, course, age, id)
        )

        connection.commit()
        cursor.close()
        connection.close()

        flash("Student updated successfully!")
        return redirect(url_for("main.index"))

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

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

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    flash("Student deleted successfully!")
    return redirect(url_for("main.index"))
