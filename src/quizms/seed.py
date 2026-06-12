"""Demo data seeding, used by the CLI ``seed`` command and tests."""

from __future__ import annotations

from .db import Database
from .repositories import (
    DuplicateKeyError,
    ParticipantRepository,
    QuestionRepository,
    ScoreRepository,
)

_QUESTIONS = [
    (1, "Which language is this project written in?", "Java", "Python", "C++", "Rust", "B"),
    (
        2,
        "Which SQL clause filters rows returned by a query?",
        "ORDER BY",
        "GROUP BY",
        "WHERE",
        "HAVING",
        "C",
    ),
    (
        3,
        "What does HTML stand for?",
        "HyperText Markup Language",
        "HighText Machine Language",
        "Hyperlink and Text Markup Language",
        "Home Tool Markup Language",
        "A",
    ),
    (
        4,
        "Which data structure works on the FIFO principle?",
        "Stack",
        "Queue",
        "Tree",
        "Graph",
        "B",
    ),
    (5, "Which planet is known as the Red Planet?", "Venus", "Jupiter", "Mars", "Saturn", "C"),
    (
        6,
        "What is the time complexity of binary search?",
        "O(n)",
        "O(n log n)",
        "O(1)",
        "O(log n)",
        "D",
    ),
    (
        7,
        "Which company developed the Python language?",
        "Google",
        "CWI / Guido van Rossum",
        "Microsoft",
        "Sun Microsystems",
        "B",
    ),
    (8, "Which HTTP status code means 'Not Found'?", "200", "301", "404", "500", "C"),
]

_PARTICIPANTS = [
    (101, "Aarav Sharma", 16, "New Delhi", 3),
    (102, "Diya Patel", 17, "Ahmedabad", 1),
    (103, "Kabir Singh", 15, "Mumbai", 2),
    (104, "Ananya Iyer", 16, "Chennai", 4),
    (105, "Rohan Mehta", 17, "Pune", 2),
]

_SCORES = [
    (101, "Aarav Sharma", 80, 8, 2, 10),
    (102, "Diya Patel", 60, 6, 4, 10),
    (103, "Kabir Singh", 90, 9, 1, 10),
    (104, "Ananya Iyer", 70, 7, 3, 10),
    (105, "Rohan Mehta", 50, 5, 5, 10),
]


def seed_demo_data(db: Database) -> dict[str, int]:
    """Insert sample rows, skipping any that already exist.

    Returns counts of newly inserted rows per entity.
    """
    db.init_schema()
    questions = QuestionRepository(db)
    participants = ParticipantRepository(db)
    scores = ScoreRepository(db)
    inserted = {"questions": 0, "participants": 0, "scores": 0}

    for row in _QUESTIONS:
        try:
            questions.add(*row)
            inserted["questions"] += 1
        except DuplicateKeyError:
            pass
    for row in _PARTICIPANTS:
        try:
            participants.add(*row)
            inserted["participants"] += 1
        except DuplicateKeyError:
            pass
    for row in _SCORES:
        if scores.get(row[0]) is None:
            scores.record(*row)
            inserted["scores"] += 1
    return inserted
