import sqlite3
from flask import Flask, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = 'dev-key'


def get_db():
    return sqlite3.connect('hw12.db')
    conn = sqlite3.connect('hw12.db')
    conn.row_factory = sqlite3.Row
    return conn


def is_logged_in():
    return bool(session.get('logged_in'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == 'password':
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        error = 'Invalid credentials'
    return render_template_string("""
        {% if error %}<p>{{ error }}</p>{% endif %}
        <form method="POST">
            Username: <input type="text" name="username"><br>
            Password: <input type="password" name="password"><br>
            <button type="submit">Login</button>
        </form>
    """, error=error)


@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        return redirect(url_for('login'))

    conn = get_db()
    students = conn.execute('SELECT id, first_name, last_name FROM students').fetchall()
    quizzes = conn.execute('SELECT id, subject, num_questions, quiz_date FROM quizzes').fetchall()
    conn.close()

    return render_template_string("""
        <a href="/student/add">Add Student Page</a> |
        <a href="/quiz/add">Add Quiz</a> |
        <a href="/results/add">Add Quiz Result</a>
        <h3>Students</h3>
        <table border="1">
            <tr><th>ID</th><th>First Name</th><th>Last Name</th><th>Results</th></tr>
            {% for s in students %}
            <tr>
                <td>{{ s['id'] }}</td>
                <td>{{ s['first_name'] }}</td>
                <td>{{ s['last_name'] }}</td>
                <td><a href="/student/{{ s['id'] }}">Results</a></td>
            </tr>
            {% endfor %}
        </table>
        <h3>Quizzes</h3>
        <table border="1">
            <tr><th>ID</th><th>Subject</th><th>Questions</th><th>Date</th></tr>
            {% for q in quizzes %}
            <tr>
                <td>{{ q['id'] }}</td>
                <td>{{ q['subject'] }}</td>
                <td>{{ q['num_questions'] }}</td>
                <td>{{ q['quiz_date'] }}</td>
            </tr>
            {% endfor %}
        </table>
    """, students=students, quizzes=quizzes)


@app.route('/student/add', methods=['GET', 'POST'])
def add_student():
    if not is_logged_in():
        return redirect(url_for('login'))

    error = None
    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        if first_name and last_name:
            conn = get_db()
            conn.execute(
                'INSERT INTO students (first_name, last_name) VALUES (?, ?)',
                (first_name, last_name)
            )
            conn.commit()
            conn.close()
            return redirect(url_for('dashboard'))
        error = 'Could not add student'

    return render_template_string("""
        {% if error %}<p>{{ error }}</p>{% endif %}
        <form method="POST">
            First Name: <input type="text" name="first_name"><br>
            Last Name: <input type="text" name="last_name"><br>
            <button type="submit">Add Student</button>
        </form>
    """, error=error)


@app.route('/quiz/add', methods=['GET', 'POST'])
def add_quiz():
    if not is_logged_in():
        return redirect(url_for('login'))

    error = None
    if request.method == 'POST':
        subject = request.form.get('subject', '').strip()
        num_questions = request.form.get('num_questions', '').strip()
        quiz_date = request.form.get('quiz_date', '').strip()
        if subject and num_questions.isdigit() and quiz_date:
            conn = get_db()
            conn.execute(
                'INSERT INTO quizzes (subject, num_questions, quiz_date) VALUES (?, ?, ?)',
                (subject, int(num_questions), quiz_date)
            )
            conn.commit()
            conn.close()
            return redirect(url_for('dashboard'))
        error = 'Could not add quiz'

    return render_template_string("""
        {% if error %}<p>{{ error }}</p>{% endif %}
        <form method="POST">
            Subject: <input type="text" name="subject"><br>
            Number of Questions: <input type="number" name="num_questions"><br>
            Date: <input type="text" name="quiz_date"><br>
            <button type="submit">Add Quiz</button>
        </form>
    """, error=error)


@app.route('/student/<int:student_id>')
def student_results(student_id):
    if not is_logged_in():
        return redirect(url_for('login'))

    conn = get_db()
    results = conn.execute(
        'SELECT quiz_id, score FROM results WHERE student_id = ?',
        (student_id,)
    ).fetchall()
    conn.close()

    return render_template_string("""
        {% if results %}
        <table border="1">
            <tr><th>Quiz ID</th><th>Score</th></tr>
            {% for r in results %}
            <tr>
                <td>{{ r['quiz_id'] }}</td>
                <td>{{ r['score'] }}</td>
            </tr>
            {% endfor %}
        </table>
        {% else %}
        <p>No Results</p>
        {% endif %}
    """, results=results)


@app.route('/results/add', methods=['GET', 'POST'])
def add_result():
    if not is_logged_in():
        return redirect(url_for('login'))

    conn = get_db()
    students = conn.execute('SELECT id, first_name, last_name FROM students').fetchall()
    quizzes = conn.execute('SELECT id, subject FROM quizzes').fetchall()
    error = None

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        quiz_id = request.form.get('quiz_id')
        score = request.form.get('score', '').strip()
        if score.isdigit() and 0 <= int(score) <= 100:
            conn.execute(
                'INSERT INTO results (student_id, quiz_id, score) VALUES (?, ?, ?)',
                (student_id, quiz_id, int(score))
            )
            conn.commit()
            conn.close()
            return redirect(url_for('dashboard'))
        error = 'Could not add result'

    conn.close()
    return render_template_string("""
        {% if error %}<p>{{ error }}</p>{% endif %}
        <form method="POST">
            Student:
            <select name="student_id">
                {% for s in students %}
                <option value="{{ s['id'] }}">{{ s['first_name'] }} {{ s['last_name'] }}</option>
                {% endfor %}
            </select><br>
            Quiz:
            <select name="quiz_id">
                {% for q in quizzes %}
                <option value="{{ q['id'] }}">{{ q['subject'] }}</option>
                {% endfor %}
            </select><br>
            Score: <input type="number" name="score"><br>
            <button type="submit">Add Result</button>
        </form>
    """, students=students, quizzes=quizzes, error=error)


if __name__ == '__main__':
    app.run(debug=True)
