
from flask import Flask, render_template, request, redirect, url_for, flash
from db_connection import get_connection

app = Flask(__name__)
app.secret_key = "student_management_secret_key"


# 1. DASHBOARD
@app.route('/')
def index():

    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS total FROM Students")
    total_students = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM Courses")
    total_courses = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM Enrollments")
    total_enrollments = cur.fetchone()['total']

    cur.execute("""
        SELECT city, COUNT(*) AS total
        FROM Students
        GROUP BY city
        ORDER BY total DESC
    """)
    city_data = cur.fetchall()

    cur.close()
    con.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_courses=total_courses,
        total_enrollments=total_enrollments,
        city_data=city_data
    )


# 2. VIEW ALL STUDENTS
@app.route('/students')
def students():

    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("SELECT * FROM Students ORDER BY student_id")
    data = cur.fetchall()

    cur.close()
    con.close()

    return render_template('students.html', students=data)


# 3. ADD STUDENT
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    if request.method == 'POST':

        name = request.form['student_name'].strip()
        age = request.form['age']
        gender = request.form['gender']
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        city = request.form['city'].strip()

        if not name or not age or not gender or not email or not city:
            flash("Please fill in all required fields.")
            return redirect(url_for('add_student'))

        con = get_connection()
        cur = con.cursor()

        query = """
        INSERT INTO Students
        (student_name, age, gender, email, phone, city)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (name, age, gender, email, phone, city)

        try:
            cur.execute(query, values)
            con.commit()
            flash("Student added successfully!")

        except Exception:
            con.rollback()
            flash("Could not add student. Check whether the email already exists.")

        finally:
            cur.close()
            con.close()

        return redirect(url_for('students'))

    return render_template('add_student.html')


# 4. EDIT STUDENT
@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    con = get_connection()
    cur = con.cursor(dictionary=True)

    if request.method == 'POST':

        name = request.form['student_name'].strip()
        age = request.form['age']
        gender = request.form['gender']
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        city = request.form['city'].strip()

        try:
            cur.execute("""
                UPDATE Students
                SET student_name=%s, age=%s, gender=%s,
                    email=%s, phone=%s, city=%s
                WHERE student_id=%s
            """, (name, age, gender, email, phone, city, id))

            con.commit()
            flash("Student updated successfully!")

        except Exception:
            con.rollback()
            flash("Unable to update student. Check the email address.")

        finally:
            cur.close()
            con.close()

        return redirect(url_for('students'))

    cur.execute("SELECT * FROM Students WHERE student_id=%s", (id,))
    student = cur.fetchone()

    cur.close()
    con.close()

    if student is None:
        flash("Student not found.")
        return redirect(url_for('students'))

    return render_template('edit_student.html', student=student)


# 5. DELETE STUDENT
@app.route('/delete_student/<int:id>', methods=['POST'])
def delete_student(id):

    con = get_connection()
    cur = con.cursor()

    try:
        # Delete related enrollments first
        cur.execute(
            "DELETE FROM Enrollments WHERE student_id=%s",
            (id,)
        )

        cur.execute(
            "DELETE FROM Students WHERE student_id=%s",
            (id,)
        )

        con.commit()
        flash("Student deleted successfully!")

    except Exception:
        con.rollback()
        flash("Unable to delete student.")

    finally:
        cur.close()
        con.close()

    return redirect(url_for('students'))


# 6. VIEW COURSES
@app.route('/courses')
def courses():

    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("SELECT * FROM Courses ORDER BY course_id")
    data = cur.fetchall()

    cur.close()
    con.close()

    return render_template('courses.html', courses=data)


# 7. ADD COURSE
@app.route('/add_course', methods=['GET', 'POST'])
def add_course():

    if request.method == 'POST':

        name = request.form['course_name'].strip()
        duration = request.form['duration'].strip()
        fees = request.form['fees']

        if not name or not duration or not fees:
            flash("Please fill in all course fields.")
            return redirect(url_for('add_course'))

        con = get_connection()
        cur = con.cursor()

        try:
            cur.execute("""
                INSERT INTO Courses (course_name, duration, fees)
                VALUES (%s, %s, %s)
            """, (name, duration, fees))

            con.commit()
            flash("Course added successfully!")

        except Exception:
            con.rollback()
            flash("Unable to add course.")

        finally:
            cur.close()
            con.close()

        return redirect(url_for('courses'))

    return render_template('add_course.html')


# 8. VIEW ENROLLMENTS
@app.route('/enrollments')
def enrollments():

    con = get_connection()
    cur = con.cursor(dictionary=True)

    cur.execute("""
        SELECT
            e.enrollment_id,
            s.student_name,
            c.course_name,
            e.enrollment_date
        FROM Enrollments e
        JOIN Students s
            ON e.student_id = s.student_id
        JOIN Courses c
            ON e.course_id = c.course_id
        ORDER BY e.enrollment_id DESC
    """)

    data = cur.fetchall()

    cur.close()
    con.close()

    return render_template('enrollments.html', enrollments=data)


# 9. ENROLL STUDENT
@app.route('/enroll_student', methods=['GET', 'POST'])
def enroll_student():

    con = get_connection()
    cur = con.cursor(dictionary=True)

    if request.method == 'POST':

        student_id = request.form['student_id']
        course_id = request.form['course_id']
        enrollment_date = request.form['enrollment_date']

        try:
            cur.execute("""
                INSERT INTO Enrollments
                (student_id, course_id, enrollment_date)
                VALUES (%s, %s, %s)
            """, (student_id, course_id, enrollment_date))

            con.commit()
            flash("Student enrolled successfully!")

        except Exception:
            con.rollback()
            flash("Enrollment failed. This student may already be enrolled in this course.")

        finally:
            cur.close()
            con.close()

        return redirect(url_for('enrollments'))

    cur.execute("SELECT student_id, student_name FROM Students ORDER BY student_name")
    students_list = cur.fetchall()

    cur.execute("SELECT course_id, course_name FROM Courses ORDER BY course_name")
    courses_list = cur.fetchall()

    cur.close()
    con.close()

    return render_template(
        'enroll_student.html',
        students=students_list,
        courses=courses_list
    )


if __name__ == '__main__':
    app.run(debug=True)
