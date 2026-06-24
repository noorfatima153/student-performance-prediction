from flask import Flask, render_template, request, redirect, session
import mysql.connector
import joblib

app = Flask(__name__)
app.secret_key = "secret"

model = joblib.load("model.pkl")

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Noor457495",
    database="studentdb"
)

cursor = db.cursor()

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username,password))
        user = cursor.fetchone()

        if user:
            session['user'] = username
            return redirect('/dashboard')

    return render_template("login.html")


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("INSERT INTO users(username,password) VALUES(%s,%s)", (username,password))
        db.commit()

        return redirect('/')

    return render_template("register.html")


@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')
    return render_template("dashboard.html")


@app.route('/students')
def students():
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    return render_template("students.html", students=data)


@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        dept = request.form['department']
        att = request.form['attendance']
        study = request.form['study_hours']
        marks = request.form['previous_marks']

        cursor.execute("""
        INSERT INTO students(name,age,department,attendance,study_hours,previous_marks)
        VALUES(%s,%s,%s,%s,%s,%s)
        """,(name,age,dept,att,study,marks))

        db.commit()
        return redirect('/students')

    return render_template("add_student.html")


@app.route('/delete/<int:id>')
def delete(id):
    cursor.execute("DELETE FROM students WHERE id=%s",(id,))
    db.commit()
    return redirect('/students')


@app.route('/predict', methods=['GET','POST'])
def predict():
    result = None
    grade = None

    if request.method == 'POST':
        name = request.form['name']
        attendance = float(request.form['attendance'])
        study = float(request.form['study_hours'])
        marks = float(request.form['previous_marks'])

        pred = model.predict([[attendance,study,marks]])[0]
        result = round(pred,2)

        if result >= 80:
            grade = "A"
        elif result >= 70:
            grade = "B"
        elif result >= 60:
            grade = "C"
        else:
            grade = "F"

        cursor.execute("""
        INSERT INTO predictions(student_name,attendance,study_hours,previous_marks,predicted_marks,grade)
        VALUES(%s,%s,%s,%s,%s,%s)
        """,(name,attendance,study,marks,result,grade))

        db.commit()

    return render_template("prediction.html", result=result, grade=grade)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)