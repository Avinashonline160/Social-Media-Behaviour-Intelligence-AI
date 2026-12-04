
import sqlite3
from pathlib import Path
from datetime import datetime

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "social_ai.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Reel content table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reels (
            reel_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            caption TEXT,
            creator TEXT,
            duration INTEGER DEFAULT 30,
            emoji TEXT
        )
    """)

    # User interaction table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_activity (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            reel_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            watch_seconds REAL DEFAULT 0,
            watch_percentage REAL DEFAULT 0,
            timestamp TEXT NOT NULL,
            source TEXT DEFAULT 'simulator',
            FOREIGN KEY (reel_id) REFERENCES reels(reel_id)
        )
    """)

    conn.commit()

    # Insert sample Reels only if database is empty
    cursor.execute("SELECT COUNT(*) FROM reels")
    count = cursor.fetchone()[0]

    if count == 0:
        sample_reels = [
            (1, "Learn Python in 30 Days", "Technology",
             "Start your journey into Python programming.",
             "Code Academy", 30, "💻"),

            (2, "How AI Actually Works", "Technology",
             "Discover the basics of artificial intelligence.",
             "AI Explorer", 35, "🤖"),

            (3, "The Secret of Mathematics", "Education",
             "Make difficult mathematics easier with these tricks.",
             "Study World", 25, "📚"),

            (4, "Study Smarter Not Harder", "Education",
             "Simple study techniques for students.",
             "Student Hub", 30, "🎓"),

            (5, "5 Minute Home Workout", "Fitness",
             "A quick workout you can do anywhere.",
             "Fit Life", 40, "💪"),

            (6, "Healthy Morning Routine", "Fitness",
             "Build a healthy daily routine.",
             "Health Zone", 30, "🏃"),

            (7, "When Exams Are Near", "Comedy",
             "Every student's exam-time situation.",
             "Funny World", 25, "😂"),

            (8, "Funny College Moments", "Comedy",
             "Relatable college life situations.",
             "College Memes", 30, "🤣"),

            (9, "Top 5 Gaming Tricks", "Gaming",
             "Improve your gaming skills.",
             "Game Zone", 35, "🎮"),

            (10, "Amazing Gaming Setup", "Gaming",
             "Explore an incredible gaming setup.",
             "Tech Gamer", 30, "🕹️"),

            (11, "Never Give Up", "Motivation",
             "Small steps create big achievements.",
             "Daily Motivation", 30, "🔥"),

            (12, "Build Your Future", "Motivation",
             "Consistency is more important than speed.",
             "Success Mindset", 35, "🚀")
        ]

        cursor.executemany("""
            INSERT INTO reels
            (reel_id, title, category, caption,
             creator, duration, emoji)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_reels)

    conn.commit()
    conn.close()


def get_all_reels():
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        "SELECT * FROM reels ORDER BY reel_id"
    ).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def save_interaction(
    user_id,
    reel_id,
    action,
    watch_seconds
):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "SELECT duration FROM reels WHERE reel_id = ?",
        (reel_id,)
    )

    result = cursor.fetchone()

    if result is None:
        conn.close()
        raise ValueError("Reel not found")

    duration = result[0]

    watch_seconds = max(0, min(float(watch_seconds), duration))
    watch_percentage = (watch_seconds / duration) * 100

    cursor.execute("""
        INSERT INTO user_activity
        (user_id, reel_id, action, watch_seconds,
         watch_percentage, timestamp, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        reel_id,
        action,
        watch_seconds,
        round(watch_percentage, 2),
        datetime.now().isoformat(timespec="seconds"),
        "simulator"
    ))

    conn.commit()
    conn.close()


def get_user_activity(user_id):
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT
            a.event_id,
            a.user_id,
            r.title,
            r.category,
            a.action,
            a.watch_seconds,
            a.watch_percentage,
            a.timestamp
        FROM user_activity a
        JOIN reels r ON a.reel_id = r.reel_id
        WHERE a.user_id = ?
        ORDER BY a.event_id DESC
    """, (user_id,)).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def get_user_stats(user_id):
    conn = get_connection()

    result = conn.execute("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN action = 'like' THEN 1 ELSE 0 END),
            SUM(CASE WHEN action = 'dislike' THEN 1 ELSE 0 END),
            SUM(CASE WHEN action = 'save' THEN 1 ELSE 0 END),
            SUM(CASE WHEN action = 'skip' THEN 1 ELSE 0 END),
            COALESCE(AVG(watch_percentage), 0)
        FROM user_activity
        WHERE user_id = ?
    """, (user_id,)).fetchone()

    conn.close()

    return {
        "interactions": result[0] or 0,
        "likes": result[1] or 0,
        "dislikes": result[2] or 0,
        "saves": result[3] or 0,
        "skips": result[4] or 0,
        "avg_watch": round(result[5] or 0, 2)
    }
