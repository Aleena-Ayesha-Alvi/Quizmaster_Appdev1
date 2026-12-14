"""Build instance/demo_database.sqlite3: the quiz content plus demo-only accounts.

Run from the repo root:  python scripts/build_demo_db.py
"""
import os
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["SQLALCHEMY_DATABASE_URI"] = "sqlite:///demo_database.sqlite3"

from werkzeug.security import generate_password_hash  # noqa: E402

from app import app  # noqa: E402
from backend.models import Chapter, Question, Quiz, Score, Subject, User, db  # noqa: E402

target = os.path.join(app.instance_path, "demo_database.sqlite3")
if os.path.exists(target):
    os.remove(target)

with app.app_context():
    db.create_all()
    db.session.add_all([
        User(username="admin@demo.com", password=generate_password_hash("Admin@123"), role=0, name="Demo Admin",
             qualification="-", date_of_birth=date(2000, 1, 1), college_name="-", mobile_no="9000000000"),
        User(username="student@demo.com", password=generate_password_hash("Student@123"), role=1, name="Demo Student",
             qualification="B.Sc.", date_of_birth=date(2003, 5, 1), college_name="Demo College", mobile_no="9000000001"),
    ])
    # Clean demo content (no personal data).
    CONTENT = {
        ("Python Programming", "Core Python for data work"): {
            ("Basics", "Types, operators and control flow"): {
                "Python Basics Quiz": [
                    ("What is the output of type(3 / 2)?", "<class 'int'>", "<class 'float'>", "<class 'str'>", "Error", "opt2"),
                    ("Which keyword defines a function?", "func", "define", "def", "lambda", "opt3"),
                    ("What does len([1, [2, 3], 4]) return?", "3", "4", "2", "Error", "opt1"),
                    ("Which data type is immutable?", "list", "dict", "set", "tuple", "opt4"),
                ],
            },
            ("Pandas", "DataFrames and analysis"): {
                "Pandas Essentials": [
                    ("Which method shows the first 5 rows?", "df.top()", "df.head()", "df.first()", "df.start()", "opt2"),
                    ("How do you count missing values per column?", "df.isna().sum()", "df.count_na()", "df.null()", "df.missing()", "opt1"),
                    ("Which groups rows by a column?", "df.split()", "df.cluster()", "df.groupby()", "df.bucket()", "opt3"),
                ],
            },
        },
        ("Database Management", "SQL and relational design"): {
            ("SQL Queries", "SELECT, JOIN, GROUP BY"): {
                "SQL Fundamentals": [
                    ("Which clause filters groups after aggregation?", "WHERE", "HAVING", "ORDER BY", "LIMIT", "opt2"),
                    ("Which JOIN keeps all rows from the left table?", "INNER JOIN", "RIGHT JOIN", "LEFT JOIN", "CROSS JOIN", "opt3"),
                    ("A primary key must be…", "unique and not null", "a number", "auto-incremented", "indexed twice", "opt1"),
                ],
            },
        },
        ("Statistics", "Statistics for data science"): {
            ("Descriptive Statistics", "Centre and spread"): {
                "Mean, Median & Spread": [
                    ("Median of 3, 7, 1, 9, 5?", "5", "7", "3", "25", "opt1"),
                    ("Which measure is most robust to outliers?", "Mean", "Range", "Median", "Variance", "opt3"),
                    ("Standard deviation is the square root of…", "the mean", "the variance", "the range", "the IQR", "opt2"),
                ],
            },
        },
    }
    for (sname, sdesc), chapters in CONTENT.items():
        subj = Subject(subj_name=sname, subj_desc=sdesc)
        db.session.add(subj)
        db.session.flush()
        for (cname, cdesc), quizzes in chapters.items():
            ch = Chapter(subject_id=subj.id, chapter_name=cname, chapt_desc=cdesc)
            db.session.add(ch)
            db.session.flush()
            for qname, questions in quizzes.items():
                quiz = Quiz(chapter_id=ch.id, quiz_name=qname, quiz_date=date(2026, 12, 15),
                            duration=datetime.strptime("00:10:00", "%H:%M:%S").time(), remarks="Demo quiz")
                db.session.add(quiz)
                db.session.flush()
                for q, a, b, c, d, correct in questions:
                    db.session.add(Question(quiz_id=quiz.id, question=q, opt1=a, opt2=b, opt3=c, opt4=d, correct_option=correct))
    db.session.commit()
    student = User.query.filter_by(username="student@demo.com").first()
    for i, q in enumerate(Quiz.query.all()):
        db.session.add(Score(quiz_id=q.id, user_id=student.id, time_taken=datetime(2026, 12, 1) + timedelta(days=i), total_score=[2, 3, 1, 2][i % 4]))
    db.session.commit()
    print({m.__name__: m.query.count() for m in (User, Subject, Chapter, Quiz, Question, Score)})
