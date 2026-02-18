from flask import Flask, render_template, request, redirect, jsonify
import mysql.connector
import joblib
import os
from datetime import datetime

# =============================
# MATPLOTLIB FIX (IMPORTANT)
# =============================
import matplotlib
matplotlib.use('Agg')   # Prevents "main thread is not in main loop" error
import matplotlib.pyplot as plt

plt.style.use('dark_background')

app = Flask(__name__)

# =============================
# LOAD ML MODEL
# =============================
model = joblib.load("models/model.pkl")
vectorizer = joblib.load("models/tfidf.pkl")

# =============================
# DATABASE CONNECTION
# =============================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="gap2goal"
)
cursor = db.cursor(dictionary=True)


# =============================
# HOME PAGE
# =============================
@app.route('/')
def home():
    cursor.execute("SELECT role_name FROM roles")
    roles = cursor.fetchall()
    return render_template("index.html", roles=roles)


# =============================
# ANALYZE ROUTE
# =============================
@app.route('/analyze', methods=['POST'])
def analyze():

    branch = request.form['branch']
    year = request.form['year']
    domain = request.form['domain']
    desired_role = request.form['role']
    skills_input = request.form['skills']

    # Save temporary user (role pending if AI predict)
    cursor.execute("""
        INSERT INTO users (branch, year, domain, skills, role)
        VALUES (%s,%s,%s,%s,%s)
    """, (branch, year, domain, skills_input, "Pending"))
    db.commit()
    user_id = cursor.lastrowid

    # =============================
    # IF AI PREDICT
    # =============================
    if desired_role == "":

        skills_clean = skills_input.lower()
        tfidf_input = vectorizer.transform([skills_clean])

        probabilities = model.predict_proba(tfidf_input)[0]
        roles = model.classes_

        role_probs = list(zip(roles, probabilities))
        role_probs.sort(key=lambda x: x[1], reverse=True)

        top_roles = role_probs[:3]

        return render_template("role_selection.html",
                               user_id=user_id,
                               roles=top_roles)

    # =============================
    # IF ROLE SELECTED MANUALLY
    # =============================
    else:
        cursor.execute("UPDATE users SET role=%s WHERE id=%s",
                       (desired_role, user_id))
        db.commit()

        return redirect(f"/analysis/{user_id}")


# =============================
# ROLE SELECTION FROM AI
# =============================
@app.route('/select_role/<int:user_id>/<role>')
def select_role(user_id, role):

    cursor.execute("UPDATE users SET role=%s WHERE id=%s",
                   (role, user_id))
    db.commit()

    return redirect(f"/analysis/{user_id}")


# =============================
# ANALYSIS PAGE
# =============================
@app.route('/analysis/<int:user_id>')
def analysis(user_id):

    cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()

    cursor.execute("""
        SELECT s.id, s.skill_name, s.level
        FROM skills s
        JOIN roles r ON s.role_id = r.id
        WHERE r.role_name = %s
        ORDER BY FIELD(s.level,'Basic','Intermediate','Advanced')
    """, (user['role'],))

    required_skills = cursor.fetchall()

    user_skills = [s.strip().lower() for s in user['skills'].split(",")]

    matched = []
    missing = []

    for skill in required_skills:

        if skill['skill_name'].lower() in user_skills:
            matched.append(skill)
        else:
            missing.append(skill)

        # Prevent duplicate progress insert
        cursor.execute("""
            SELECT id FROM progress
            WHERE user_id=%s AND skill_id=%s
        """, (user_id, skill['id']))

        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO progress (user_id, skill_id)
                VALUES (%s,%s)
            """, (user_id, skill['id']))

    db.commit()

    match_percent = (len(matched) / len(required_skills)) * 100 if required_skills else 0
    resume_score = round(match_percent * 0.9, 2)

    return render_template("analysis.html",
                           role=user['role'],
                           matched=matched,
                           missing=missing,
                           percent=round(match_percent, 2),
                           resume_score=resume_score,
                           user_id=user_id)


# =============================
# DASHBOARD PAGE
# =============================
@app.route('/dashboard/<int:user_id>')
def dashboard(user_id):

    os.makedirs("static/charts", exist_ok=True)

    cursor.execute("SELECT COUNT(*) as total FROM progress WHERE user_id=%s", (user_id,))
    total = cursor.fetchone()['total'] or 1

    cursor.execute("SELECT COUNT(*) as done FROM progress WHERE user_id=%s AND completed=1", (user_id,))
    done = cursor.fetchone()['done'] or 0

    remaining = total - done

    # -----------------------
    # BAR CHART
    # -----------------------
    plt.figure(figsize=(6,4))
    plt.bar(['Completed','Remaining'], [done, remaining],
            color=['#10b981','#ef4444'])
    plt.title("Skill Completion Status")
    plt.xlabel("Category")
    plt.ylabel("Number of Skills")
    plt.savefig("static/charts/bar.png", transparent=True)
    plt.close()

    # -----------------------
    # PIE CHART
    # -----------------------
    plt.figure(figsize=(6,4))
    plt.pie([done, remaining],
            labels=['Completed','Remaining'],
            autopct='%1.1f%%',
            colors=['#10b981','#ef4444'])
    plt.title("Skill Gap Percentage")
    plt.savefig("static/charts/pie.png", transparent=True)
    plt.close()

    # -----------------------
    # LINE CHART (Progress Over Time)
    # -----------------------
    cursor.execute("""
        SELECT DATE(completed_at) as date, COUNT(*) as count
        FROM progress
        WHERE user_id=%s AND completed=1
        GROUP BY DATE(completed_at)
    """, (user_id,))
    data = cursor.fetchall()

    dates = [str(d['date']) for d in data]
    counts = [d['count'] for d in data]

    plt.figure(figsize=(6,4))
    plt.plot(dates, counts,
             marker='o',
             color='#06b6d4',
             linewidth=2)
    plt.title("Progress Over Time")
    plt.xlabel("Date")
    plt.ylabel("Skills Completed")
    plt.grid(alpha=0.3)
    plt.xticks(rotation=45)
    plt.savefig("static/charts/line.png", transparent=True)
    plt.close()

    return render_template("dashboard.html",
                           user_id=user_id,
                           done=done,
                           remaining=remaining)


# =============================
# ROADMAP PAGE
# =============================
@app.route('/roadmap/<int:user_id>')
def roadmap(user_id):

    cursor.execute("""
        SELECT p.skill_id, p.completed, s.skill_name, s.level
        FROM progress p
        JOIN skills s ON p.skill_id = s.id
        WHERE p.user_id = %s
        ORDER BY FIELD(s.level,'Basic','Intermediate','Advanced')
    """, (user_id,))

    skills = cursor.fetchall()

    return render_template("roadmap.html",
                           skills=skills,
                           user_id=user_id)


# =============================
# UPDATE SKILL (TOGGLE)
# =============================
@app.route('/update_skill', methods=['POST'])
def update_skill():

    user_id = request.form['user_id']
    skill_id = request.form['skill_id']

    cursor.execute("""
        UPDATE progress
        SET completed = CASE WHEN completed=1 THEN 0 ELSE 1 END,
            completed_at = %s
        WHERE user_id=%s AND skill_id=%s
    """, (datetime.now(), user_id, skill_id))

    db.commit()

    return jsonify({"status": "success"})


# =============================
if __name__ == "__main__":
    app.run(debug=True)