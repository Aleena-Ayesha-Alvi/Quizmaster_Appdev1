#App Routes 

from flask import Flask,render_template,request,redirect,url_for,flash,session
from .models import *
from flask import current_app as app
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash

# ---------------------------------------------------------------------------
# Access control: every route except the public ones needs a logged-in session.
# Admin routes need role 0; user routes can only be opened for your own username.
# ---------------------------------------------------------------------------
PUBLIC_ENDPOINTS = {"home", "register", "login", "logout", "static"}
USER_ENDPOINTS = {"user_dashboard", "view_quiz", "start_quizuser", "submit_quiz",
                  "usersearch", "scores", "summary"}


@app.before_request
def require_login():
    endpoint = request.endpoint
    if endpoint is None or endpoint in PUBLIC_ENDPOINTS:
        return None
    if "username" not in session:
        return redirect(url_for("login"))
    url_name = (request.view_args or {}).get("name")
    if endpoint in USER_ENDPOINTS:
        if session.get("role") != 1 or (url_name is not None and url_name != session["username"]):
            return redirect(url_for("login"))
        return None
    # everything else is an admin route
    if session.get("role") != 0 or (url_name is not None and url_name != session["username"]):
        return redirect(url_for("login"))
    return None


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))



@app.route('/')
def home():
    return render_template('index.html')

# this route is to get the user registered on the database

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('user_name')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        qualification = request.form.get('qualification')
        date_of_birth = request.form.get('dob')
        college_name = request.form.get('college_name')
        mobile_no = request.form.get('mobile_no')

        # Convert date input to Python date type
        date_of_birth_date = datetime.strptime(date_of_birth, '%Y-%m-%d').date()

        # Check if user already exists
        user = User.query.filter_by(username=username).first()
        if user:
            return render_template('signup.html', err_msg="User Already Exists")

        # Create new user
        new_user = User(username=username, password=generate_password_hash(password), name=full_name, qualification=qualification, date_of_birth=date_of_birth_date, college_name=college_name, mobile_no=mobile_no)
        db.session.add(new_user)
        db.session.commit()

        return render_template('login.html', err_msg="Registration complete! Now, log in and start exploring")

    return render_template('signup.html', err_msg="")

# this route is to get the user logged in to the system

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        uname = request.form.get('user_name')
        password = request.form.get('password')
        user = User.query.filter_by(username=uname).first()

        if user and check_password_hash(user.password, password or ""):
            session.clear()
            session["username"] = user.username
            session["role"] = user.role
            if user.role == 0:  # Admin
                return redirect(url_for('admin_dashboard', name=uname))
            elif user.role == 1:  # Regular User
                return redirect(url_for('user_dashboard', name=uname))
        return render_template('login.html', err_msg="Invalid User Name or Password")

    return render_template('login.html', err_msg="")


# this route is to redirect the admin to the admin dashboard

@app.route('/admin_dashboard/<name>', methods=['GET', 'POST'])
def admin_dashboard(name):
    subjects = Subject.query.all()
    return render_template('admin_dashboard.html', name=name, subjects=subjects)



# this route is to add subjects to the database
@app.route('/add_subjects/<name>', methods=['GET', 'POST'])
def add_subjects(name):
    if request.method == 'POST':
        subj_name = request.form.get('subject_name')
        subj_desc = request.form.get('subject_description')
        new_subject = Subject(subj_name=subj_name, subj_desc=subj_desc)
        db.session.add(new_subject)
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))

    return render_template('add_subjects.html', name=name)

# this route is to edit subjects in the database
@app.route('/edit_subject/<id>/<name>', methods=['GET', 'POST'])
def edit_subject(id, name):
    subject = Subject.query.get(id)
    if request.method == 'POST':
        subject.subj_name = request.form.get('subject_name')
        subject.subj_desc = request.form.get('subject_description')
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))
    
    return render_template('edit_subject.html', name=name, subject=subject)

# this route is to delete subjects from the database
@app.route('/delete_subject/<id>/<name>', methods=['GET', 'POST'])
def delete_subject(id, name):
    subject = Subject.query.get(id)
    if subject:
        db.session.delete(subject)
        db.session.commit()
    return redirect(url_for('admin_dashboard', name=name))

# this route is to add chapter to the database under different subjects
@app.route('/add_chapters/<subject_id>/<name>', methods=['GET', 'POST'])
def add_chapters(subject_id, name):
    if request.method == 'POST':
        chapter_name = request.form.get('chapter_name')
        chapt_desc = request.form.get('chapter_description')
        new_chapter = Chapter(subject_id=subject_id, chapter_name=chapter_name, chapt_desc=chapt_desc)
        db.session.add(new_chapter)
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))

    return render_template('add_chapters.html', name=name, subject_id=subject_id)


# this route is to edit chapter in the database under different subjects
@app.route('/edit_chapter/<id>/<name>', methods=['GET', 'POST'])
def edit_chapter(id, name):
    chapter = Chapter.query.get(id)
    if request.method == 'POST':
        chapter.chapter_name = request.form.get('chapter_name')
        chapter.chapt_desc = request.form.get('chapter_description')
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))
    
    return render_template('edit_chapter.html', name=name, chapter=chapter)

# this route is to delete chapter from the database
@app.route('/delete_chapter/<id>/<name>', methods=['GET', 'POST'])
def delete_chapter(id, name):
    chapter = Chapter.query.get(id)
    if chapter:
        db.session.delete(chapter)
        db.session.commit()
    return redirect(url_for('admin_dashboard', name=name))

# this route is to add quiz to the database under different chapters
@app.route('/add_quiz/<chapter_id>/<name>', methods=['GET', 'POST'])
def add_quiz(chapter_id, name):
    if request.method == 'POST':
        quiz_name = request.form.get('quiz_name')
        quiz_date = request.form.get('quiz_date')  
        duration = request.form.get('duration')  
        remarks = request.form.get('remarks')  
        
        # this is to convert duration to time type
        duration = datetime.strptime(duration, '%H:%M').time()
        
        new_quiz = Quiz(
            chapter_id=chapter_id,
            quiz_name=quiz_name,
            quiz_date=datetime.strptime(quiz_date, '%Y-%m-%d').date(),  # Convert string to date
            duration=duration,
            remarks=remarks
        )
        db.session.add(new_quiz)
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))

    return render_template('add_quiz.html', name=name, chapter_id=chapter_id)

# this route is to edit quiz in the database under different chapters
@app.route('/edit_quiz/<id>/<name>', methods=['GET', 'POST'])
def edit_quiz(id, name):
    quiz = Quiz.query.get(id)
    if request.method == 'POST':
        quiz.quiz_name = request.form.get('quiz_name')
        quiz.quiz_desc = request.form.get('quiz_description')
        quiz.quiz_date = request.form.get('quiz_date')  
        quiz.duration = request.form.get('duration')  
        quiz.remarks = request.form.get('remarks')  
        
        # this is to convert duration to time type

        quiz.duration = datetime.strptime(quiz.duration, '%H:%M').time()
        
        # Convert quiz_date to date type
        quiz.quiz_date = datetime.strptime(quiz.quiz_date, '%Y-%m-%d').date()
        
        db.session.commit()
        return redirect(url_for('admin_dashboard', name=name))
    
    return render_template('edit_quiz.html', name=name, quiz=quiz)

# this route is to delete quiz from the database under different chapters
@app.route('/delete_quiz/<id>/<name>', methods=['GET', 'POST'])
def delete_quiz(id, name):
    quiz = Quiz.query.get(id)
    if quiz:
        db.session.delete(quiz)
        db.session.commit()
    else:
        flash('Quiz not found!', 'error')
    return redirect(url_for('admin_dashboard', name=name))

# this route is to get the quiz dashboard for admin
@app.route('/admin_quiz_dashboard/<name>', methods=['GET', 'POST'])
def admin_quiz_dashboard(name):
    quizzes = Quiz.query.all()
    return render_template('admin_quiz_dashboard.html', name=name, quizzes=quizzes)


 #this route is to add question to databse under different quizzes

@app.route('/add_question/<int:quiz_id>/<name>', methods=['GET', 'POST'])
def add_question(quiz_id, name):
    quiz = Quiz.query.get_or_404(quiz_id)  

    if request.method == 'POST':
        question_text = request.form['question']
        opt1 = request.form['opt1']
        opt2 = request.form['opt2']
        opt3 = request.form['opt3']
        opt4 = request.form['opt4']
        correct_option = request.form['correct_option']

        # here we are creating a question object
        question = Question(
            quiz_id=quiz.id,
            question=question_text,
            opt1=opt1,
            opt2=opt2,
            opt3=opt3,
            opt4=opt4,
            correct_option=correct_option
        )

        db.session.add(question)
        db.session.commit()

        flash('Question added successfully!', 'success')

        if 'add_more' in request.form:
            return redirect(url_for('add_question', quiz_id=quiz_id, name=name))
        else:
            return redirect(url_for('admin_quiz_dashboard', name=name))

    return render_template('add_ques.html', quiz=quiz, name=name)


@app.route('/quiz_questions/<int:quiz_id>/<name>', methods=['GET'])
def quiz_questions(quiz_id, name):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    return render_template('quiz_questions.html', quiz=quiz, questions=questions, name=name)

# this route is to delete question from the database under different quizzes
@app.route('/delete_question/<int:question_id>/<int:quiz_id>/<name>', methods=['GET'])
def delete_question(question_id, quiz_id, name):
    question = Question.query.get_or_404(question_id)
    
    # Delete the question
    db.session.delete(question)
    db.session.commit()

    flash('Question deleted successfully!', 'success')

    return redirect(url_for('quiz_questions', quiz_id=quiz_id, name=name))

# this route is to edit questions in the database under different quizzes

@app.route('/edit_question/<int:question_id>/<name>', methods=['GET', 'POST'])
def edit_question(question_id, name):
    question = Question.query.get_or_404(question_id)  

    # here we are handling form submission under the edit question route to update the question
    if request.method == 'POST':
        question_text = request.form['question']
        opt1 = request.form['opt1']
        opt2 = request.form['opt2']
        opt3 = request.form['opt3']
        opt4 = request.form['opt4']
        correct_option = request.form['correct_option']

        # Update the question details
        question.question = question_text
        question.opt1 = opt1
        question.opt2 = opt2
        question.opt3 = opt3
        question.opt4 = opt4
        question.correct_option = correct_option

        db.session.commit()

        flash('Question updated successfully!', 'success')
        return redirect(url_for('quiz_questions', quiz_id=question.quiz_id, name=name))

    return render_template('edit_ques.html', question=question, name=name)


# this route is to get the user dashboard for user
#user dasboard
@app.route('/user_dashboard/<name>', methods=['GET', 'POST'])
def user_dashboard(name):
    quizzes = Quiz.query.all()
    user = User.query.filter_by(username=name).first()
    today = datetime.today().date()
    return render_template('user_dashboard.html', name=name, quizzes=quizzes, today=today)

# this route is to get/view the quiz details for user
@app.route('/view_quiz_details/<int:quiz_id>/<name>', methods=['GET', 'POST'])
def view_quiz(quiz_id, name):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('view_quiz_details.html', name=name, quiz=quiz)

# thiis route is to startt the quiz
@app.route('/start_quizuser/<int:quiz_id>/<name>', methods=['GET', 'POST'])
def start_quizuser(quiz_id, name):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz.id).all()
    return render_template('start_quizuser.html', name=name, quiz=quiz, questions=questions)

# this route is to submit the quiz
@app.route('/submit_quiz/<int:quiz_id>/<name>', methods=['POST'])
def submit_quiz(quiz_id, name):
    quiz = Quiz.query.filter_by(id=quiz_id).first()  
    user = User.query.filter_by(username=name).first()

    if quiz and user:
        total_score = 0
        for question in quiz.questions:  
            user_answer = request.form.get(f'question_{question.id}')
            if user_answer == question.correct_option:
                total_score += 1

        #  here we are saving the score to the database
        newscore = Score(
            quiz_id=quiz_id, 
            user_id=user.id,  
            time_taken=datetime.now(),
            total_score=total_score  
        )
        db.session.add(newscore)
        db.session.commit()
        user_scores = db.session.query(Score, Quiz).join(Quiz).filter(Score.user_id == user.id).all()


        
    return render_template('user_score.html', name=name, user_scores=user_scores)

# here we are searching the subject and chapter in the database  for admin dashboard
def search_subject(search_txt):
    subjects = Subject.query.filter(Subject.subj_name.ilike(f"%{search_txt}%")).all()
    return subjects

def search_chapter(search_txt):
    chapters = Chapter.query.filter(Chapter.chapter_name.ilike(f"%{search_txt}%")).all()
    subjects = [chapter.subjects for chapter in chapters]
    return subjects

# here we are searching the quiz name or subject name in the database for user dashboard
def search_quiz_name_or_subject(search_term):
    if search_term:
        # Search quizzes based on subject name or quiz name
        return Quiz.query.join(Chapter).join(Subject).filter(
            (Subject.subj_name.ilike(f'%{search_term}%')) | 
            (Quiz.quiz_name.ilike(f'%{search_term}%'))
        ).all()
    return []


# this route is to search the subject and chapter in the database for admin dashboard
@app.route('/adminsearch/<name>', methods=['GET', 'POST'])
def search(name):
    if request.method == 'POST':
        search_txt = request.form.get('search_txt')
        by_subject = search_subject(search_txt)
        by_chapter = search_chapter(search_txt)
        

        if by_subject:
            return render_template('admin_dashboard.html', name=name, subjects=by_subject)
        elif by_chapter:
            return render_template('admin_dashboard.html', name=name, subjects=by_chapter)
    return redirect(url_for('admin_dashboard', name=name))

# this route is to search the quiz name or subject name in the database for user dashboard  
@app.route('/usersearch/<name>', methods=['GET', 'POST'])
def usersearch(name):
    if request.method == 'POST':
        search_txt = request.form.get('search_txt')

        if search_txt: 
            quizzes = search_quiz_name_or_subject(search_txt)
            
            today = datetime.now().date()
            
            return render_template('user_dashboard.html', name=name, quizzes=quizzes, today=today)
    return redirect(url_for('user_dashboard', name=name))


# this route is to get the score of the user from the database for user dashboard

@app.route('/scores/<name>', methods=['GET', 'POST'])
def scores(name):
    user = User.query.filter_by(username=name).first()  
    if not user:
        return redirect(url_for('home'))  

    user_scores = (
        db.session.query(Score, Quiz)  # Query Score and Quiz models
        .join(Quiz, Score.quiz_id == Quiz.id)  # Join with Quiz based on quiz_id
        .filter(Score.user_id == user.id)  # Filter scores by user_id
        .order_by(Score.time_taken.desc())  # Order by time_taken in descending order
        .all()  # Execute the query and fetch all results
    )

    return render_template('score.html', name=name, user_scores=user_scores)  # Render the scores page with the fetched scores


# Admin Summary Route
from collections import defaultdict
import matplotlib.pyplot as plt
import io
import base64
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

# this route is to get the admin summary of the quiz attempts and user details from the database   
@app.route('/admin_summary', methods=['GET'])
def admin_summary():
    #admin
    name = session.get("username", "Admin")  

    # here we are getting the quiz attempts data from the database 

    quiz_attempts = db.session.query(Score.time_taken, Subject.subj_name.label('subject')) \
        .join(Quiz, Score.quiz_id == Quiz.id) \
        .join(Chapter, Quiz.chapter_id == Chapter.id) \
        .join(Subject, Chapter.subject_id == Subject.id) \
        .all()
    
    #defaultdict for counting the number of attempts
    month_counts = defaultdict(int)
    subject_counts = defaultdict(int)

    for time_stamp, subject in quiz_attempts:
        month = time_stamp.strftime('%B')  # extracting month from timestamp
        month_counts[month] += 1
        subject_counts[subject] += 1

    # Monthly Bar Chart 
    fig_month_bar, ax = plt.subplots(figsize=(6, 4), facecolor='#121212')
    ax.set_facecolor('#121212')
    ax.bar(month_counts.keys(), month_counts.values(), color='#00E5FF', edgecolor='white')
    ax.set_xlabel('Month', color='white')
    ax.set_ylabel('Total Quiz Attempts', color='white')
    ax.set_title('Overall Quiz Attempts (Monthly)', color='white')

    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    ax.spines['bottom'].set_color('white')
    ax.spines['left'].set_color('white')

    img_month_bar = io.BytesIO()
    FigureCanvas(fig_month_bar).print_png(img_month_bar)
    img_month_bar.seek(0)
    month_bar_chart_url = base64.b64encode(img_month_bar.getvalue()).decode('utf8')

    #Subject Pie Chart 
    fig_subject_pie = plt.figure(figsize=(6, 4), facecolor='#121212')
    colors = ['#FF5733', '#33FF57', '#3380FF', '#FF33C4', '#FFD700']
    plt.pie(
        subject_counts.values(), labels=subject_counts.keys(), autopct='%1.1f%%',
        startangle=90, colors=colors, textprops={'color': 'white'}
    )
    plt.title('Overall Quiz Attempts by Subject', color='white')

    img_subject_pie = io.BytesIO()
    FigureCanvas(fig_subject_pie).print_png(img_subject_pie)
    img_subject_pie.seek(0)
    subject_pie_chart_url = base64.b64encode(img_subject_pie.getvalue()).decode('utf8')

    users_list = User.query.filter(User.role == 1).all()

    return render_template(
        'admin_summary.html',
        name=name,
        month_bar_chart_url=month_bar_chart_url,
        subject_pie_chart_url=subject_pie_chart_url,
        users_list=users_list  
    )


# User Summary Route
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
from io import BytesIO
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

# this route is to get the user summary of the quiz attempts and user details from the database 
@app.route('/user_summary/<name>', methods=['GET'])
def summary(name):
    user = User.query.filter_by(username=name).first()

    user_scores = (
        db.session.query(Score, Quiz.quiz_name, Subject.subj_name.label('subject'), Score.time_taken)
        .join(Quiz, Score.quiz_id == Quiz.id)
        .join(Chapter, Quiz.chapter_id == Chapter.id)
        .join(Subject, Chapter.subject_id == Subject.id)
        .filter(Score.user_id == user.id)
        .all()
    )

    subject_counts = {}
    month_counts = {}

    for score, quiz_name, subject, time_taken in user_scores:
        month = time_taken.strftime('%B')
        subject_counts[subject] = subject_counts.get(subject, 0) + 1
        month_counts[month] = month_counts.get(month, 0) + 1

    # Subject-wise Pie Chart
    fig_subject_pie = plt.figure(figsize=(6, 4), facecolor='#121212')
    colors = ['#FF5733', '#33FF57', '#3380FF', '#FF33C4', '#FFD700']  # Bright colors for dark theme
    plt.pie(
        subject_counts.values(), labels=subject_counts.keys(), autopct='%1.1f%%',
        startangle=90, colors=colors, textprops={'color': 'white'}
    )
    plt.title('Subject-wise Quiz Attempts', color='white')

    img_subject_pie = io.BytesIO()
    FigureCanvas(fig_subject_pie).print_png(img_subject_pie)
    img_subject_pie.seek(0)
    subject_pie_chart_url = base64.b64encode(img_subject_pie.getvalue()).decode('utf8')

    #Month-wise Bar Chart
    fig_month_bar, ax = plt.subplots(figsize=(6, 4), facecolor='#121212')
    ax.set_facecolor('#121212')
    ax.bar(month_counts.keys(), month_counts.values(), color='#00E5FF', edgecolor='white')
    ax.set_xlabel('Month', color='white')
    ax.set_ylabel('Attempt Count', color='white')
    ax.set_title('Month-wise Quiz Attempts', color='white')

    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    ax.spines['bottom'].set_color('white')
    ax.spines['left'].set_color('white')

    img_month_bar = io.BytesIO()
    FigureCanvas(fig_month_bar).print_png(img_month_bar)
    img_month_bar.seek(0)
    month_bar_chart_url = base64.b64encode(img_month_bar.getvalue()).decode('utf8')

    return render_template(
        'user_summary.html', name=name, subject_counts=subject_counts, month_counts=month_counts,
        subject_pie_chart_url=subject_pie_chart_url, month_bar_chart_url=month_bar_chart_url
    )


