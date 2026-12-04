import sqlite3
import json

DB_NAME = "career_quiz.db"

async def init_db():
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.cursor()
        
        # Table to store questions and JSON-formatted career weights
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_text TEXT NOT NULL,
                options_json TEXT NOT NULL
            )
        """)
        
        # Table to store user results
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_results (
                user_id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                recommended_career TEXT NOT NULL,
                scores_json TEXT NOT NULL,
                taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Check if questions already exist; if not, seed default ones
        cursor.execute("SELECT COUNT(*) FROM questions")
        count = cursor.fetchone()[0]
        
        if count == 0:
            sample_questions = [
                (
                    "How do you prefer to solve a difficult problem?",
                    json.dumps([
                        {"label": "Write code or analyze data", "weights": {"Software Engineer": 3, "Data Scientist": 2, "IT Specialist": 2}},
                        {"label": "Brainstorm visual or written ideas", "weights": {"UX/UI Designer": 3, "Content Creator": 2, "Architect": 2}},
                        {"label": "Organize a team and delegate tasks", "weights": {"Project Manager": 3, "Entrepreneur": 2, "Freelance Consultant": 2, "Business Analyst": 2}},
                        {"label": "Help someone directly one-on-one", "weights": {"Healthcare Specialist": 3, "Counselor": 2}}
                    ])
                ),
                (
                    "Which work environment sounds most appealing?",
                    json.dumps([
                        {"label": "Remote setup with dual monitors", "weights": {"Software Engineer": 2, "Data Scientist": 3, "IT Specialist": 2}},
                        {"label": "A bustling design studio or agency", "weights": {"UX/UI Designer": 3, "Content Creator": 2, "Architect": 2}},
                        {"label": "Fast-paced corporate boardroom", "weights": {"Project Manager": 2, "Entrepreneur": 3, "Freelance Consultant": 2}},
                        {"label": "Hospital, clinic, or community center", "weights": {"Healthcare Specialist": 3, "Counselor": 2, "IT Specialist": 2}}
                    ])
                ),
                (
                    "What gives you the biggest sense of achievement?",
                    json.dumps([
                        {"label": "Automating a boring manual task", "weights": {"Software Engineer": 3, "Data Scientist": 2, "IT Specialist": 2}},
                        {"label": "Making something look and feel intuitive", "weights": {"UX/UI Designer": 3, "Content Creator": 2, "Architect": 2}},
                        {"label": "Launching a profitable product or event", "weights": {"Entrepreneur": 3, "Project Manager": 2, "Freelance Consultant": 2}},
                        {"label": "Improving someone's physical or mental health", "weights": {"Healthcare Specialist": 2, "Counselor": 3, "IT Specialist": 2}}
                    ])
                ),
                (
                    "How do you prefer to spend your free time?",
                    json.dumps([
                        {"label": "Learning new programming languages", "weights": {"Software Engineer": 3, "Data Scientist": 2, "IT Specialist": 2}},
                        {"label": "Sketching, designing, or creating content", "weights": {"UX/UI Designer": 3, "Content Creator": 2, "Architect": 2}},
                        {"label": "Networking and attending business events", "weights": {"Entrepreneur": 3, "Project Manager": 2, "Freelance Consultant": 2}},
                        {"label": "Volunteering or helping others in need", "weights": {"Healthcare Specialist": 2, "Counselor": 3, "IT Specialist": 2}}
                    ])
                ),
                (
                    "How much money do you want to make in your career?",
                    json.dumps([
                        {"label": "A modest living", "weights": {"Healthcare Specialist": 2, "Counselor": 3, "IT Specialist": 2}},
                        {"label": "A comfortable lifestyle", "weights": {"Software Engineer": 2, "Data Scientist": 3, "IT Specialist": 2}},
                        {"label": "Substantial wealth", "weights": {"Entrepreneur": 3, "Project Manager": 2, "Freelance Consultant": 2, "IT Specialist": 2}}
                    ])
                ),
                (
                    "What subjects or topics do you enjoy learning about the most?",
                    json.dumps([
                        {"label": "Technology, coding, and data", "weights": {"Software Engineer": 3, "Data Scientist": 2, "IT Specialist": 2}},
                        {"label": "Design, art, and creativity", "weights": {"UX/UI Designer": 3, "Content Creator": 2, "Architect": 2}},
                        {"label": "Business, management, and strategy", "weights": {"Entrepreneur": 3, "Project Manager": 2, "Freelance Consultant": 2, "IT Specialist": 2}},
                        {"label": "Health, psychology, and human behavior", "weights": {"Healthcare Specialist": 2, "Counselor": 3, "Psychologist": 3, "Neuroscientist": 2, "Doctor": 2}}
                    ])
                ),
                (
                    "Would you rather work with data, people, or things?", 
                    json.dumps([
                        {"label": "Data", "weights": {"Software Engineer": 3, "Data Scientist": 3, "IT Specialist": 2}},
                        {"label": "People", "weights": {"Healthcare Specialist": 3, "Counselor": 3, "IT Specialist": 2}},
                        {"label": "Things", "weights": {"Entrepreneur": 3, "Project Manager": 3, "IT Specialist": 2}}
                    ])
                ),
                (
                    "Do you enjoy working in high-pressure environments?", 
                    json.dumps([
                        {"label": "Yes, I thrive under pressure", "weights": {"Entrepreneur": 3, "Project Manager": 3, "Software Engineer": 2, "Data Scientist": 2, "Architect": 2, "Neuroscientist": 2, "Doctor": 2, "Psychologist": 2}},
                        {"label": "No, I prefer a calm and steady pace", "weights": {"Healthcare Specialist": 3, "Counselor": 3, "UX/UI Designer": 2, "Content Creator": 2, "Freelance Consultant": 2, "IT Specialist": 2}}
                    ])
                ),
                (
                    "Can you multitask effectively, or do you prefer focusing on one task at a time?", 
                    json.dumps([
                        {"label": "I can multitask effectively", "weights": {"Entrepreneur": 3, "Project Manager": 3, "Software Engineer": 2, "Data Scientist": 2, "Architect": 2, "Neuroscientist": 2, "Doctor": 2, "Psychologist": 2}},
                        {"label": "I prefer focusing on one task at a time", "weights": {"Healthcare Specialist": 3, "Counselor": 3, "UX/UI Designer": 2, "Content Creator": 2, "Freelance Consultant": 2, "IT Specialist": 2}}
                    ])
                ),
                (
                    "Do you prefer freelance work, a traditional job, starting your own business, or working in a corporate environment?",
                    json.dumps([
                        {"label": "Freelance work", "weights": {"Freelance Consultant": 3, "Content Creator": 3, "UX/UI Designer": 2, "Entrepreneur": 2, "Architect": 1}},
                        {"label": "A traditional job", "weights": {"Software Engineer": 3, "Data Scientist": 3, "Healthcare Specialist": 3, "Counselor": 3, "IT Specialist": 2}},
                        {"label": "Starting your own business", "weights": {"Entrepreneur": 3, "Project Manager": 2, "Freelance Consultant": 2}},
                        {"label": "Working in a corporate environment", "weights": {"Project Manager": 3, "Architect": 3, "Software Engineer": 2, "Data Scientist": 2, "IT Specialist": 2}}
                    ])
                )
            ]
            cursor.executemany(
                "INSERT INTO questions (question_text, options_json) VALUES (?, ?)",
                sample_questions
            )
        db.commit()


async def get_all_questions():
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.cursor()
        cursor.execute("SELECT id, question_text, options_json FROM questions")
        rows = cursor.fetchall()
        return [
            {"id": r[0], "question": r[1], "options": json.loads(r[2])}
            for r in rows
        ]

async def save_user_result(user_id: int, username: str, career: str, scores: dict):
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO user_results (user_id, username, recommended_career, scores_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username,
                recommended_career=excluded.recommended_career,
                scores_json=excluded.scores_json,
                taken_at=CURRENT_TIMESTAMP
        """, (user_id, username, career, json.dumps(scores)))
        db.commit()

async def get_user_result(user_id: int):
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.cursor()
        cursor.execute(
            "SELECT recommended_career, scores_json, taken_at FROM user_results WHERE user_id = ?",
            (user_id,)
        )
        return cursor.fetchone()
