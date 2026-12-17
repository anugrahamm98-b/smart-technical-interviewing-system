import random
from flask import Flask, render_template, request, redirect, session
from io import BytesIO
from backend.linked_list import LinkedList
from backend.queue import InterviewQueue
from backend.stack import AnswerStack
from backend.expression import check_expression
from backend.tree import BinaryTree
from backend.tree import BinarySearchTree
from backend.graph import Graph
from backend.search_sort import linear_search
from backend.search_sort import binary_search
from backend.search_sort import bubble_sort
from backend.search_sort import insertion_sort
from backend.database import get_db_connection
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from backend.algorithmic_problems import (
    greedy_activity_selection,
    knapsack_questions,
    solve_n_queens
)
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.platypus import HRFlowable
from flask import send_file
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable
)

# MOCK TEST QUESTIONS
import random

MOCK_QUESTIONS = [
    {
        "language": "Python",
        "question": "Which keyword defines a function in Python?",
        "options": ["func", "def", "function", "define"],
        "answer": "def"
    },
    {
        "language": "Python",
        "question": "Which data type stores True or False?",
        "options": ["int", "str", "bool", "list"],
        "answer": "bool"
    },
    {
        "language": "Java",
        "question": "Which keyword is used to inherit a class in Java?",
        "options": ["implements", "extends", "inherits", "superclass"],
        "answer": "extends"
    },
    {
        "language": "Java",
        "question": "Which method is the usual entry point of a Java application?",
        "options": ["start()", "run()", "main()", "init()"],
        "answer": "main()"
    },
    {
        "language": "C",
        "question": "Which function displays formatted output in C?",
        "options": ["scanf()", "printf()", "print()", "display()"],
        "answer": "printf()"
    },
    {
        "language": "C++",
        "question": "Which operator is used for scope resolution in C++?",
        "options": [".", "::", "->", ":"],
        "answer": "::"
    },
    {
        "language": "SQL",
        "question": "Which SQL command retrieves data from a table?",
        "options": ["GET", "OPEN", "SELECT", "FETCH ALL"],
        "answer": "SELECT"
    },
    {
        "language": "HTML",
        "question": "Which HTML tag creates a hyperlink?",
        "options": ["<link>", "<a>", "<href>", "<url>"],
        "answer": "<a>"
    },
    {
        "language": "CSS",
        "question": "Which CSS property changes text colour?",
        "options": ["font-style", "background", "color", "text-type"],
        "answer": "color"
    },
    {
        "language": "Data Structures",
        "question": "Which data structure follows LIFO?",
        "options": ["Queue", "Stack", "Tree", "Graph"],
        "answer": "Stack"
    },
    {
        "language": "Algorithms",
        "question": "Binary search works best on which type of data?",
        "options": [
            "Unsorted data",
            "Sorted data",
            "Random objects",
            "Empty data only"
        ],
        "answer": "Sorted data"
    },
    {
        "language": "Python",
        "question": "Which symbol starts a comment in Python?",
        "options": ["//", "#", "/*", "--"],
        "answer": "#"
    }
]
# ==================================================
# FLASK APPLICATION
# ==================================================

app = Flask(__name__)

app.secret_key = "smart-technical-interview-system-secret"


# ==================================================
# DATA STRUCTURES
# ==================================================

# Linked List for registered users
user_list = LinkedList()

# Queue for interview questions
question_queue = InterviewQueue()

# Stack for interview answers
answer_stack = AnswerStack()

# ==================================================
# SETUP QUESTIONS TABLE
# ==================================================

def setup_questions_table():

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether questions table exists
    cursor.execute("SHOW TABLES LIKE 'questions'")
    table_exists = cursor.fetchone()

    if table_exists is None:

        cursor.execute("""
            CREATE TABLE questions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                category VARCHAR(100) NOT NULL,
                difficulty VARCHAR(50) NOT NULL,
                question TEXT NOT NULL,
                expected_answer TEXT NOT NULL,
                keywords VARCHAR(500) NOT NULL
            )
        """)

        connection.commit()

        print("Questions table created successfully.")

    else:

        # Get existing columns
        cursor.execute("SHOW COLUMNS FROM questions")
        columns = [row[0] for row in cursor.fetchall()]

        # Add difficulty if missing
        if "difficulty" not in columns:
            cursor.execute("""
                ALTER TABLE questions
                ADD COLUMN difficulty VARCHAR(50) DEFAULT 'Easy'
            """)
            print("difficulty column added.")

        # Add expected_answer if missing
        if "expected_answer" not in columns:
            cursor.execute("""
                ALTER TABLE questions
                ADD COLUMN expected_answer TEXT
            """)
            print("expected_answer column added.")

        # Add keywords if missing
        if "keywords" not in columns:
            cursor.execute("""
                ALTER TABLE questions
                ADD COLUMN keywords VARCHAR(500)
            """)
            print("keywords column added.")

        connection.commit()

    cursor.close()
    connection.close()



# ==================================================
# SETUP FEEDBACK TABLE
# ==================================================

def setup_feedback_table():

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether feedback table exists
    cursor.execute("SHOW TABLES LIKE 'feedback'")
    table_exists = cursor.fetchone()

    if table_exists is None:

        cursor.execute("""
            CREATE TABLE feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                rating INT NOT NULL,
                difficulty VARCHAR(50) NOT NULL,
                comments TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

        print("Feedback table created successfully.")

    cursor.close()
    connection.close()




# ==================================================
# GET QUESTIONS FROM MYSQL
# ==================================================

def get_questions_from_database():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, category, difficulty, question, expected_answer, keywords
        FROM questions
        ORDER BY id ASC
        """
    )

    questions = cursor.fetchall()

    cursor.close()
    connection.close()

    return questions


# ==================================================
# ADMIN ACCOUNT
# ==================================================

ADMIN_USERNAME = "admin"

ADMIN_PASSWORD = generate_password_hash("admin123")

  

# ==================================================
# HOME
# ==================================================

@app.route("/")
def home():

    if "username" in session:
        return redirect("/dashboard")

    if "admin" in session:
        return redirect("/admin/dashboard")

    return render_template("index.html")


# ==================================================
# USER REGISTRATION
# ==================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    message = ""

    if request.method == "POST":

        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # Check empty fields
        if not username or not email or not password or not confirm_password:
            message = "All fields are required."
            return render_template("register.html", message=message)

        # Check password confirmation
        if password != confirm_password:
            message = "Passwords do not match."
            return render_template("register.html", message=message)

        # Connect to MySQL
        connection = get_db_connection()
        cursor = connection.cursor()

        # Your MySQL table uses 'name', not 'username'
        cursor.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username, email)
        )

        existing_user = cursor.fetchone()

        if existing_user is not None:

            cursor.close()
            connection.close()

            message = "Username or email already exists."
            return render_template("register.html", message=message)

        # Hash password
        hashed_password = generate_password_hash(password)

        # Save user in MySQL
        cursor.execute(
            """
            INSERT INTO users (username, email, password)
            VALUES (%s, %s, %s)
            """,
            (username, email, hashed_password)
        )

        connection.commit()

        user_id = cursor.lastrowid

        cursor.close()
        connection.close()

        # Also keep user in Linked List
        user = {
            "id": user_id,
            "username": username,
            "email": email,
            "password": hashed_password
        }

        user_list.insert(user)

        return redirect("/login")

    return render_template("register.html", message=message)




# ==================================================
# USER LOGIN
# ==================================================
@app.route("/login", methods=["GET", "POST"])
def login():

    message = ""

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        # Connect to MySQL
        connection = get_db_connection()
        cursor = connection.cursor()

        # Search user in MySQL
        cursor.execute(
            """
            SELECT id, username, email, password
            FROM users
            WHERE username = %s
            """,
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        # Check username and password
        if user is not None:

            stored_password = user[3]

            if check_password_hash(stored_password, password):

                session["username"] = user[1]
                session["user_id"] = user[0]

                return redirect("/dashboard")

        message = "Invalid username or password."

    return render_template(
        "login.html",
        message=message
    )


# ==================================================
# USER DASHBOARD
# ==================================================

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    success = request.args.get("success")

    return render_template(
        "dashboard.html",
        username=session["username"],
        success=success
    )


# ==================================================
# QUESTIONS PAGE
# ==================================================

@app.route("/questions")
def questions_page():

    if "username" not in session:
        return redirect("/login")

    questions = get_questions_from_database()

    return render_template(
        "questions.html",
        questions=questions
    )


@app.route("/select-category")
def select_category():

    if "username" not in session:
        return redirect("/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT category
        FROM questions
        WHERE category IS NOT NULL
        AND category != ''
        ORDER BY category
    """)

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    categories = [row[0] for row in rows]

    return render_template(
        "category.html",
        categories=categories
    )


# ==================================================
# START INTERVIEW
# ==================================================

@app.route("/start-interview", methods=["GET", "POST"])
def start_interview():

    if "username" not in session:
        return redirect("/login")

    # Get the selected category
    if request.method == "POST":
        selected_category = request.form.get(
            "category", ""
        ).strip()

        if not selected_category:
            return redirect("/select-category")

        session["selected_category"] = selected_category

    else:
        selected_category = session.get("selected_category")

        if not selected_category:
            return redirect("/select-category")

      
    # Fetch questions from MySQL
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, category, difficulty, question,
               expected_answer, keywords
        FROM questions
        WHERE category = %s
        """,
        (selected_category,)
    )

    rows = cursor.fetchall()

    # Shuffle questions for each new interview
    random.shuffle(rows)

    cursor.close()
    connection.close()


    if not rows:
        return render_template(
            "category.html",
            categories=[selected_category],
            error="No questions are available for this category."
        )

    # Create the queue and add all questions
    new_queue = InterviewQueue()

    for question_data in rows:
        new_queue.enqueue(question_data)

    # Get the first question
    first_question = new_queue.dequeue()
    session["current_question_id"] = first_question["id"]

    
    
    # Store the remaining question IDs in the user's session
    session["remaining_question_ids"] = [
        question["id"] for question in rows[1:]
    ]

    # Start a fresh record for this interview
    session["interview_results"] = []
    session["interview_total_questions"] = len(rows)


    return render_template(
        "interview.html",
        question=first_question,
        result=None,
        score=None,
        matched_keywords=[]
    )


# ==================================================
# SUBMIT ANSWER
# ==================================================

@app.route("/submit-answer", methods=["POST"])
def submit_answer():

    if "username" not in session:
        return redirect("/login")

    # ------------------------------------------
    # GET FORM DATA
    # ------------------------------------------

    question_id = request.form.get("question_id")

    answer = request.form.get(
        "answer",
        ""
    )

    # ------------------------------------------
    # VALIDATE ANSWER
    # ------------------------------------------

    if not question_id or not answer.strip():

        return redirect("/start-interview")

    # ------------------------------------------
    # GET QUESTION FROM MYSQL
    # ------------------------------------------

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    cursor.execute(
        """
        SELECT
            id,
            category,
            difficulty,
            question,
            expected_answer,
            keywords
        FROM questions
        WHERE id = %s
        """,
        (question_id,)
    )

    question_data = cursor.fetchone()

    cursor.close()
    connection.close()

    # ------------------------------------------
    # QUESTION NOT FOUND
    # ------------------------------------------

    if question_data is None:

        return redirect("/start-interview")

    # ==================================================
    # ANSWER CHECKING
    # ==================================================

    student_answer = answer.strip().lower()

    expected_answer = (
        question_data["expected_answer"] or ""
    ).lower().strip()

    keywords_text = (
        question_data["keywords"] or ""
    ).lower().strip()

    # ------------------------------------------
    # PREPARE KEYWORDS
    # ------------------------------------------

    keywords = [

        keyword.strip()

        for keyword in keywords_text.split(",")

        if keyword.strip()
    ]

    # ------------------------------------------
    # FIND MATCHED KEYWORDS
    # ------------------------------------------

    matched_keywords = []

    for keyword in keywords:

        if keyword in student_answer:

            matched_keywords.append(keyword)

    # ------------------------------------------
    # KEYWORD SCORE
    # ------------------------------------------

    if keywords:

        keyword_score = (
            len(matched_keywords)
            / len(keywords)
        ) * 100

    else:

        keyword_score = 0

    # ==================================================
    # EXPECTED ANSWER CHECKING
    # ==================================================

    stop_words = {

        "a",
        "an",
        "the",
        "is",
        "are",
        "was",
        "were",
        "of",
        "to",
        "in",
        "on",
        "for",
        "and",
        "or",
        "with",
        "that",
        "this",
        "it",
        "as",
        "by",
        "from",
        "into",
        "be",
        "can",
        "used",
        "use"
    }

    expected_words = [

        word.strip(".,!?():;")

        for word in expected_answer.split()

        if word.strip(".,!?():;") not in stop_words

        and len(
            word.strip(".,!?():;")
        ) > 2
    ]

    matched_expected_words = [

        word

        for word in expected_words

        if word in student_answer
    ]

    if expected_words:

        expected_score = (
            len(matched_expected_words)
            / len(expected_words)
        ) * 100

    else:

        expected_score = 0

    # ------------------------------------------
    # FINAL SCORE
    # ------------------------------------------

    score = round(
        max(
            keyword_score,
            expected_score
        )
    )

    # Complete expected answer
    if (
        expected_answer
        and expected_answer in student_answer
    ):

        score = 100

    # ==================================================
    # DETERMINE RESULT
    # ==================================================

    if score >= 60:

        result = "Correct"

    elif score >= 30:

        result = "Partially Correct"

    else:

        result = "Incorrect"

    # ==================================================
    # STORE ANSWER IN STACK
    # ==================================================

    attempt = {

        "username":
            session["username"],

        "question_id":
            question_data["id"],

        "question":
            question_data["question"],

        "category":
            question_data["category"],

        "difficulty":
            question_data["difficulty"],

        "answer":
            answer.strip(),

        "expected_answer":
            question_data["expected_answer"],

        "keywords":
            question_data["keywords"],

        "matched_keywords":
            matched_keywords,

        "score":
            score,

        "result":
            result
    }

    answer_stack.push(attempt)

    
    # Save this answer's result for the current interview
    interview_results = session.get("interview_results", [])

    # Avoid counting the same question twice
    interview_results = [
        item for item in interview_results
        if item["question_id"] != question_data["id"]
    ]

    interview_results.append({
        "question_id": question_data["id"],
        "score": score,
        "result": result
    })

    session["interview_results"] = interview_results
    session["current_question_id"] = question_data["id"]
    session.modified = True

    # ==================================================
    # SHOW ANSWER RESULT
    # ==================================================

    return render_template(

        "interview.html",

        question=question_data,

        result=result,

        score=score,

        matched_keywords=matched_keywords
    )




# ==================================================
# NEXT QUESTION AND INTERVIEW COMPLETION
# ==================================================



@app.route("/next-question")
def next_question():

    if "username" not in session:
        return redirect("/login")

    remaining_ids = session.get("remaining_question_ids", [])
    results = session.get("interview_results", [])
    total_questions = session.get("interview_total_questions", 0)
    current_id = session.get("current_question_id")

    # Check whether the current question has been answered
    answered_ids = {
        item["question_id"] for item in results
    }

    if current_id not in answered_ids:
        return redirect("/start-interview")

    # If every question has been answered, finish the interview
    if len(answered_ids) >= total_questions and total_questions > 0:

        total_score = round(
            sum(item["score"] for item in results) / len(results)
        ) if results else 0

        return render_template(
            "interview_complete.html",
            total_score=total_score,
            answered_questions=len(answered_ids),
            total_questions=total_questions
        )

    # Get the next question from the remaining IDs
    if not remaining_ids:
        return render_template(
            "interview_complete.html",
            total_score=0,
            answered_questions=len(answered_ids),
            total_questions=total_questions
        )

    next_id = remaining_ids.pop(0)
    session["remaining_question_ids"] = remaining_ids

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, category, difficulty, question,
               expected_answer, keywords
        FROM questions
        WHERE id = %s
        """,
        (next_id,)
    )

    question = cursor.fetchone()

    cursor.close()
    connection.close()

    if question is None:
        return redirect("/next-question")

    # Update the current question ID
    session["current_question_id"] = question["id"]
    session.modified = True

    return render_template(
        "interview.html",
        question=question,
        result=None,
        score=None,
        matched_keywords=[]
    )


# ==================================================
# DEBUG QUESTIONS
# ==================================================

@app.route("/debug-questions")
def debug_questions():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            id,
            question,
            expected_answer,
            keywords
        FROM questions
        ORDER BY id
    """)

    questions = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "debug_questions.html",
        questions=questions
    )


# ==================================================
# EXPRESSION CHECKING
# ==================================================

@app.route("/expression", methods=["GET", "POST"])
def expression():

    result = None

    if request.method == "POST":

        expression_value = request.form["expression"]

        if check_expression(expression_value):
            result = "Valid Expression"
        else:
            result = "Invalid Expression"

    return render_template(
        "interview.html",
        question=None,
        result=result
    )



# ==================================================
# STUDENT FEEDBACK
# ==================================================

@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    if "username" not in session:
        return redirect("/login")

    message = ""

    if request.method == "POST":

        rating_text = request.form.get("rating", "").strip()
        difficulty = request.form.get("difficulty", "").strip()
        comments = request.form.get("comments", "").strip()

        try:
            rating = int(rating_text)
        except ValueError:
            rating = 0

        if rating < 1 or rating > 5:
            message = "Please select a rating from 1 to 5."

        elif difficulty not in ["Easy", "Medium", "Hard"]:
            message = "Please select a valid difficulty level."

        elif not comments:
            message = "Please enter your feedback comments."

        else:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO feedback
                    (username, rating, difficulty, comments)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    session["username"],
                    rating,
                    difficulty,
                    comments
                )
            )

            connection.commit()
            cursor.close()
            connection.close()

            return render_template(
                "feedback.html",
                message="Thank you! Your feedback has been submitted."
            )

    return render_template(
        "feedback.html",
        message=message
    )


# ==================================================
# ADMIN LOGIN
# ==================================================

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    message = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME:

            if check_password_hash(
                ADMIN_PASSWORD,
                password
            ):

                session["admin"] = username

                return redirect("/admin/dashboard")

        message = "Invalid admin username or password."

    return render_template(
        "admin_login.html",
        message=message
    )





# ==================================================
# ADMIN DASHBOARD
# ==================================================


@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin-login")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Total number of questions
        cursor.execute("SELECT COUNT(*) AS total FROM questions")
        total_questions = cursor.fetchone()["total"]

        # Existing student feedback
        cursor.execute("""
            SELECT username, rating, difficulty, comments, created_at
            FROM feedback
            ORDER BY created_at DESC
        """)
        feedbacks = cursor.fetchall()

        # Mock test feedback
        cursor.execute("""
            SELECT username, rating, comments, created_at
            FROM mock_test_feedback
            ORDER BY created_at DESC
        """)
        mock_feedbacks = cursor.fetchall()

        # Load categories from the database
        cursor.execute("""
            SELECT DISTINCT category
            FROM questions
            WHERE category IS NOT NULL
              AND TRIM(category) != ''
            ORDER BY category
        """)
        categories = [
            row["category"] for row in cursor.fetchall()
        ]

        # Read selected category
        selected_category = request.args.get(
            "category", ""
        ).strip()

        # Load questions for the selected category
        if selected_category:
            cursor.execute("""
                SELECT id, category, difficulty, question,
                       expected_answer, keywords
                FROM questions
                WHERE LOWER(TRIM(category)) = LOWER(TRIM(%s))
                ORDER BY id DESC
            """, (selected_category,))
        else:
            # Show all questions when All Categories is selected
            cursor.execute("""
                SELECT id, category, difficulty, question,
                       expected_answer, keywords
                FROM questions
                ORDER BY id DESC
            """)

        questions = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "admin_dashboard.html",
        total_questions=total_questions,
        feedbacks=feedbacks,
        mock_feedbacks=mock_feedbacks,
        categories=categories,
        questions=questions,
        selected_category=selected_category,
        message=request.args.get("message")
    )


# ==================================================
# ADMIN ADD QUESTION PAGE
# ==================================================

@app.route("/admin/add-question", methods=["GET", "POST"])
def admin_add_question():

    if "admin" not in session:
        return redirect("/admin-login")

    message = ""

    if request.method == "POST":

        category = request.form.get("category", "").strip()
        difficulty = request.form.get("difficulty", "").strip()
        question = request.form.get("question", "").strip()
        expected_answer = request.form.get("expected_answer", "").strip()
        keywords = request.form.get("keywords", "").strip()

        if not all([
            category, difficulty, question,
            expected_answer, keywords
        ]):
            message = "Please fill in all fields."

        elif difficulty not in ["Easy", "Medium", "Hard"]:
            message = "Please select a valid difficulty."

        else:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO questions
                    (category, difficulty, question,
                     expected_answer, keywords)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    category,
                    difficulty,
                    question,
                    expected_answer,
                    keywords
                )
            )

            connection.commit()
            cursor.close()
            connection.close()

            return redirect(
                "/admin/add-question?message=Question added successfully."
            )

    message = request.args.get("message", message)

    return render_template(
        "admin_add_question.html",
        message=message
    )


# ==================================================
# ADMIN STUDENT FEEDBACK PAGE
# ==================================================

@app.route("/admin/feedback")
def admin_feedback():

    if "admin" not in session:
        return redirect("/admin-login")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, username, rating, difficulty,
               comments, created_at
        FROM feedback
        ORDER BY created_at DESC
        """
    )

    feedbacks = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin_feedback.html",
        feedbacks=feedbacks
    )


# ==================================================
# ADMIN MOCK TEST FEEDBACK
# ==================================================

@app.route("/admin/mock-test-feedback")
def admin_mock_test_feedback():

    if "admin" not in session:
        return redirect("/admin-login")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, username, rating, comments, created_at
        FROM mock_test_feedback
        ORDER BY created_at DESC
    """)

    feedbacks = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin_mock_feedback.html",
        feedbacks=feedbacks
    )

# ==================================================
# ADMIN MANAGE QUESTIONS PAGE
# ==================================================


@app.route('/admin/manage-questions', methods=['GET', 'POST'])
def admin_manage_questions():
    if not session.get('admin'):
        return redirect('/admin-login')

    selected_category = request.args.get(
        'category',
        request.form.get('category', '')
    ).strip()

    conn = get_db_connection()

    if conn is None:
        return "Database connection failed. Check your MySQL configuration."

    cursor = conn.cursor(dictionary=True)

    try:
        # Load all available categories from the database
        cursor.execute("""
            SELECT DISTINCT category
            FROM questions
            WHERE category IS NOT NULL AND category != ''
            ORDER BY category
        """)
        categories = [
            row['category'] for row in cursor.fetchall()
        ]

        # Show all questions, or filter by the selected category
        if selected_category:
            cursor.execute("""
                SELECT id, category, difficulty, question,
                       expected_answer, keywords
                FROM questions
                WHERE LOWER(TRIM(category)) = LOWER(TRIM(%s))
                ORDER BY id DESC
            """, (selected_category,))
        else:
            cursor.execute("""
                SELECT id, category, difficulty, question,
                       expected_answer, keywords
                FROM questions
                ORDER BY id DESC
            """)

        questions = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template(
        'admin_manage_questions.html',
        questions=questions,
        categories=categories,
        selected_category=selected_category
    )


# ==================================================
# ADMIN LOGOUT
# ==================================================

@app.route("/admin-logout")
def admin_logout():

    session.pop("admin", None)

    return redirect("/")


# ==================================================
# USER LOGOUT
# ==================================================

@app.route("/logout")
def logout():

    session.pop("username", None)
    session.pop("user_id", None)

    return redirect("/")

# ==================================================
# PHASE 2 - HIERARCHICAL AND GRAPH STRUCTURES
# ==================================================

@app.route("/phase2")
def phase2():

    if "username" not in session:
        return redirect("/login")

    # ------------------------------------------
    # BINARY TREE
    # ------------------------------------------

    binary_tree = BinaryTree()

    tree_values = [10, 20, 30, 40, 50, 60, 70]

    for value in tree_values:
        binary_tree.insert(value)

    preorder = binary_tree.preorder()
    inorder = binary_tree.inorder()
    postorder = binary_tree.postorder()

    # ------------------------------------------
    # BINARY SEARCH TREE
    # ------------------------------------------

    bst = BinarySearchTree()

    bst_values = [50, 30, 70, 20, 40, 60, 80]

    for value in bst_values:
        bst.insert(value)

    bst_inorder = bst.inorder()

    # Example search
    search_value = 60
    search_result = bst.search(search_value)

    # ------------------------------------------
    # GRAPH
    # ------------------------------------------

    graph = Graph()

    graph.add_edge("Python", "Data Structures")
    graph.add_edge("Python", "Algorithms")
    graph.add_edge("Data Structures", "Algorithms")
    graph.add_edge("Algorithms", "Searching")

    adjacency_list = graph.get_adjacency_list()

    bfs_result = graph.bfs("Python")

    return render_template(
        "phase2.html",

        tree_values=tree_values,

        preorder=preorder,
        inorder=inorder,
        postorder=postorder,

        bst_values=bst_values,
        bst_inorder=bst_inorder,

        search_value=search_value,
        search_result=search_result,

        adjacency_list=adjacency_list,
        bfs_result=bfs_result
    )


# ==================================================
# PHASE 3 - SEARCHING AND SORTING
# ==================================================

@app.route("/phase3", methods=["GET", "POST"])
def phase3():

    if "username" not in session:
        return redirect("/login")

    # --------------------------------------------------
    # LOAD ACTUAL INTERVIEW QUESTIONS FROM MYSQL
    # --------------------------------------------------

    questions = get_questions_from_database()

    question_list = list(questions)

    # --------------------------------------------------
    # SEARCH VARIABLES
    # --------------------------------------------------

    search_id = request.values.get("question_id", "").strip()
    search_type = request.values.get("search_type", "linear")

    linear_result = None
    binary_result = None
    search_message = None

    # --------------------------------------------------
    # CREATE QUESTION ID LIST
    # --------------------------------------------------

    question_ids = [
        question["id"]
        for question in question_list
    ]

    # --------------------------------------------------
    # LINEAR SEARCH
    # --------------------------------------------------

    if search_id and search_type == "linear":

        try:

            target_id = int(search_id)

            position = linear_search(
                question_ids,
                target_id
            )

            if position != -1:

                linear_result = question_list[position]

            else:

                search_message = (
                    f"Question ID {target_id} was not found."
                )

        except ValueError:

            search_message = (
                "Please enter a valid numeric Question ID."
            )

    # --------------------------------------------------
    # BUBBLE SORT
    # --------------------------------------------------

    bubble_sorted_ids = bubble_sort(
        question_ids.copy()
    )

    bubble_sorted_questions = []

    for question_id in bubble_sorted_ids:

        for question in question_list:

            if question["id"] == question_id:

                bubble_sorted_questions.append(question)

                break

    # --------------------------------------------------
    # INSERTION SORT
    # --------------------------------------------------

    insertion_sorted_ids = insertion_sort(
        question_ids.copy()
    )

    insertion_sorted_questions = []

    for question_id in insertion_sorted_ids:

        for question in question_list:

            if question["id"] == question_id:

                insertion_sorted_questions.append(question)

                break

    # --------------------------------------------------
    # BINARY SEARCH
    # --------------------------------------------------

    if search_id and search_type == "binary":

        try:

            target_id = int(search_id)

            position = binary_search(
                insertion_sorted_ids,
                target_id
            )

            if position != -1:

                found_id = insertion_sorted_ids[position]

                for question in question_list:

                    if question["id"] == found_id:

                        binary_result = question

                        break

            else:

                search_message = (
                    f"Question ID {target_id} was not found."
                )

        except ValueError:

            search_message = (
                "Please enter a valid numeric Question ID."
            )

    # --------------------------------------------------
    # PERFORMANCE COMPARISON
    # --------------------------------------------------

    performance = [

        {
            "algorithm": "Linear Search",
            "purpose": "Search interview questions without sorting",
            "complexity": "O(n)"
        },

        {
            "algorithm": "Binary Search",
            "purpose": "Search sorted interview question IDs",
            "complexity": "O(log n)"
        },

        {
            "algorithm": "Bubble Sort",
            "purpose": "Sort interview questions by ID",
            "complexity": "O(n²)"
        },

        {
            "algorithm": "Insertion Sort",
            "purpose": "Sort interview questions by ID",
            "complexity": "O(n²)"
        }
    ]

    # --------------------------------------------------
    # SEND DATA TO PHASE 3 PAGE
    # --------------------------------------------------

    return render_template(

        "phase3.html",

        questions=question_list,

        linear_result=linear_result,

        binary_result=binary_result,

        bubble_sorted_questions=bubble_sorted_questions,

        insertion_sorted_questions=insertion_sorted_questions,

        performance=performance,

        search_id=search_id,

        search_type=search_type,

        search_message=search_message
    )


# ==========================================
# PHASE 4: ALGORITHMIC PROBLEM SOLVING
# ==========================================

@app.route("/phase4")
def phase4():

    if "username" not in session:
        return redirect("/login")

    # 1. GREEDY: Sample interview practice activities
    activities = [
        {"name": "Python Basics", "start": 1, "end": 2},
        {"name": "Data Structures", "start": 3, "end": 5},
        {"name": "SQL Practice", "start": 0, "end": 6},
        {"name": "Algorithms", "start": 5, "end": 7},
        {"name": "Revision", "start": 8, "end": 9}
    ]

    selected_activities = greedy_activity_selection(
        activities
    )

    # 2. DYNAMIC PROGRAMMING: Use actual database questions
    questions = get_questions_from_database()

    question_items = []

    for question in questions:

        difficulty = str(
            question.get("difficulty", "Easy")
        ).lower()

        if difficulty == "hard":
            time_needed = 3
            score = 5
        elif difficulty == "medium":
            time_needed = 2
            score = 3
        else:
            time_needed = 1
            score = 2

        question_items.append({
            "id": question["id"],
            "question": question["question"],
            "category": question["category"],
            "difficulty": question["difficulty"],
            "time": time_needed,
            "score": score
        })

    time_capacity = 5

    selected_questions, total_score = knapsack_questions(
        question_items,
        time_capacity
    )

    # 3. BACKTRACKING: Solve the 4-Queens puzzle
    queen_solutions = solve_n_queens(4)

    return render_template(
        "phase4.html",
        selected_activities=selected_activities,
        selected_questions=selected_questions,
        total_score=total_score,
        time_capacity=time_capacity,
        queen_solutions=queen_solutions
    )



# ==================================================
# STUDENT RESUME BUILDER
# ==================================================

@app.route("/resume-builder", methods=["GET", "POST"])
def resume_builder():

    if "username" not in session:
        return redirect("/login")

    # Display the resume form
    if request.method == "GET":
        return render_template("resume_builder.html")

    # Collect form information
    fields = [
        ("full_name", "Full Name", True),
        ("email", "Email", True),
        ("phone", "Phone Number", False),
        ("location", "Location", False),
        ("linkedin", "LinkedIn / Portfolio", False),
        ("objective", "Career Objective", True),
        ("degree", "Degree / Course", True),
        ("college", "College / University", True),
        ("graduation", "Graduation Year", False),
        ("marks", "Percentage / CGPA", False),
        ("skills", "Technical Skills", True),
        ("projects", "Projects", False),
        ("experience", "Internships / Work Experience", False),
        ("certifications", "Certifications / Achievements", False),
    ]

    data = {}

    for key, label, required in fields:
        value = request.form.get(key, "").strip()

        if required and not value:
            return f"Please fill in the required field: {label}", 400

        data[key] = value

    # Create the PDF in memory
    pdf_buffer = BytesIO()

    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ResumeName",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#12345A"),
        fontSize=22,
        leading=27,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="ResumeSection",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#12345A"),
        fontSize=12,
        leading=15,
        spaceBefore=12,
        spaceAfter=5,
    ))

    story = [
        Paragraph(escape(data["full_name"]), styles["ResumeName"]),
    ]

    contact = " | ".join(
        value for value in [
            data["email"],
            data["phone"],
            data["location"],
            data["linkedin"],
        ] if value
    )

    if contact:
        story.append(Paragraph(escape(contact), styles["Normal"]))

    story.extend([
        Spacer(1, 8),
        HRFlowable(width="100%", color=colors.HexColor("#159BD0")),
    ])

    sections = [
        ("Career Objective", "objective"),
        ("Education", "degree"),
        ("College / University", "college"),
        ("Graduation Year", "graduation"),
        ("Percentage / CGPA", "marks"),
        ("Technical Skills", "skills"),
        ("Projects", "projects"),
        ("Internships / Work Experience", "experience"),
        ("Certifications / Achievements", "certifications"),
    ]

    for heading, key in sections:
        if data[key]:
            story.append(
                Paragraph(escape(heading), styles["ResumeSection"])
            )

            formatted_text = escape(data[key]).replace("\n", "<br/>")

            story.append(
                Paragraph(formatted_text, styles["BodyText"])
            )

    # Generate PDF
    doc.build(story)

    pdf_buffer.seek(0)

    print("Resume PDF generated successfully.")

    # Send PDF to the browser as a download
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="professional_resume.pdf",
    )


from flask import render_template, request, redirect, url_for, session
import mysql.connector


# ==================================================
# MOCK TEST - SHUFFLED QUESTIONS
# ==================================================

@app.route("/mock-test")
def mock_test():
    if "username" not in session:
        return redirect(url_for("login"))

    questions = [q.copy() for q in MOCK_QUESTIONS]
    random.shuffle(questions)

    for question in questions:
        question["options"] = question["options"].copy()
        random.shuffle(question["options"])

    # Keep the exact randomized order for scoring
    session["mock_test_questions"] = questions

    return render_template(
        "mock_test.html",
        questions=questions
    )


# ==================================================
# SUBMIT MOCK TEST - CALCULATE SCORE
# ==================================================

@app.route("/submit-mock-test", methods=["POST"])
def submit_mock_test():
    if "username" not in session:
        return redirect(url_for("login"))

    questions = session.get("mock_test_questions")

    if not questions:
        return redirect(url_for("mock_test"))

    username = session["username"]
    total = len(questions)
    correct = 0
    user_answers = {}

    for i, question in enumerate(questions):
        selected = request.form.get(f"q{i}", "")
        user_answers[i] = selected

        if selected == question["answer"]:
            correct += 1

    percentage = round((correct / total) * 100, 2)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO mock_test_results
                (username, total_questions, correct_answers,
                 score, percentage)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            username, total, correct, correct, percentage
        ))

        conn.commit()
        result_id = cursor.lastrowid

    finally:
        cursor.close()
        conn.close()

    return render_template(
        "mock_result.html",
        questions=questions,
        user_answers=user_answers,
        correct=correct,
        total=total,
        score=correct,
        percentage=percentage,
        result_id=result_id
    )

@app.route("/mock-feedback", methods=["GET", "POST"])
def mock_feedback():
    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        username = session["username"]
        rating = request.form.get("rating", type=int)
        comments = request.form.get("comments", "").strip()

        if rating not in (1, 2, 3, 4, 5):
            return "Please select a valid rating.", 400

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO mock_test_feedback
            (username, rating, comments)
            VALUES (%s, %s, %s)
        """, (username, rating, comments))

        conn.commit()
        cursor.close()
        conn.close()

        return render_template("mock_feedback.html", submitted=True)

    return render_template("mock_feedback.html", submitted=False)


@app.route("/my-mock-results")
def my_mock_results():
    if "username" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT total_questions, correct_answers, score,
               percentage, taken_at
        FROM mock_test_results
        WHERE username = %s
        ORDER BY taken_at DESC
    """, (session["username"],))

    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("my_mock_results.html", results=results)

# ==================================================
# RUN APPLICATION
# ==================================================

if __name__ == "__main__":
    setup_questions_table()
    setup_feedback_table()

    app.run(debug=True)

# ==================================================
# SETUP MOCK TEST TABLES
# ==================================================

def setup_mock_test_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mock_test_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL,
            total_questions INT NOT NULL,
            correct_answers INT NOT NULL,
            score INT NOT NULL,
            percentage DECIMAL(5,2) NOT NULL,
            taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mock_test_feedback (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL,
            rating INT NOT NULL,
            comments TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()

    print("Mock test tables are ready.")

    app.run(debug=True)