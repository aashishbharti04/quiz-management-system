"""Data repositories: validated, parameterized CRUD for each entity.

Every method validates its inputs and raises :class:`ValidationError`
with a human-readable message on bad data, so both the CLI and the web
layer can surface errors consistently.
"""

from __future__ import annotations

from .db import Database
from .models import VALID_ANSWERS, Participant, Question, Score


class ValidationError(ValueError):
    """Raised when user-supplied data fails validation."""


class DuplicateKeyError(ValidationError):
    """Raised when inserting a record whose primary key already exists."""


def _require_text(value: str, label: str, max_len: int = 1000) -> str:
    value = (value or "").strip()
    if not value:
        raise ValidationError(f"{label} is required.")
    if len(value) > max_len:
        raise ValidationError(f"{label} must be at most {max_len} characters.")
    return value


def _require_int(value: int | str, label: str, minimum: int = 0) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a whole number.") from None
    if number < minimum:
        raise ValidationError(f"{label} must be at least {minimum}.")
    return number


class QuestionRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def add(
        self,
        question_no: int | str,
        description: str,
        option_a: str,
        option_b: str,
        option_c: str,
        option_d: str,
        answer: str,
    ) -> Question:
        question = Question(
            question_no=_require_int(question_no, "Question number", minimum=1),
            description=_require_text(description, "Question description", 2000),
            option_a=_require_text(option_a, "Option A", 500),
            option_b=_require_text(option_b, "Option B", 500),
            option_c=_require_text(option_c, "Option C", 500),
            option_d=_require_text(option_d, "Option D", 500),
            answer=self._validate_answer(answer),
        )
        if self.get(question.question_no) is not None:
            raise DuplicateKeyError(f"Question #{question.question_no} already exists.")
        self.db.execute(
            "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                question.question_no,
                question.description,
                question.option_a,
                question.option_b,
                question.option_c,
                question.option_d,
                question.answer,
            ),
        )
        return question

    def update(self, question_no: int, **fields: str) -> None:
        existing = self.get(question_no)
        if existing is None:
            raise ValidationError(f"Question #{question_no} does not exist.")
        self.db.execute(
            """
            UPDATE questions
               SET description = ?, option_a = ?, option_b = ?,
                   option_c = ?, option_d = ?, answer = ?
             WHERE question_no = ?
            """,
            (
                _require_text(
                    fields.get("description", existing.description), "Question description", 2000
                ),
                _require_text(fields.get("option_a", existing.option_a), "Option A", 500),
                _require_text(fields.get("option_b", existing.option_b), "Option B", 500),
                _require_text(fields.get("option_c", existing.option_c), "Option C", 500),
                _require_text(fields.get("option_d", existing.option_d), "Option D", 500),
                self._validate_answer(fields.get("answer", existing.answer)),
                question_no,
            ),
        )

    def get(self, question_no: int) -> Question | None:
        row = self.db.query_one("SELECT * FROM questions WHERE question_no = ?", (question_no,))
        return Question.from_row(row) if row else None

    def list_all(self) -> list[Question]:
        rows = self.db.query("SELECT * FROM questions ORDER BY question_no")
        return [Question.from_row(r) for r in rows]

    def delete(self, question_no: int) -> bool:
        return self.db.execute("DELETE FROM questions WHERE question_no = ?", (question_no,)) > 0

    def count(self) -> int:
        row = self.db.query_one("SELECT COUNT(*) FROM questions")
        return int(row[0]) if row else 0

    @staticmethod
    def _validate_answer(answer: str) -> str:
        answer = (answer or "").strip().upper()
        if answer not in VALID_ANSWERS:
            raise ValidationError("Answer must be one of A, B, C or D.")
        return answer


class ParticipantRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def add(
        self,
        reg_no: int | str,
        name: str,
        age_group: int | str,
        city: str,
        appearances: int | str = 0,
    ) -> Participant:
        participant = Participant(
            reg_no=_require_int(reg_no, "Registration number", minimum=1),
            name=_require_text(name, "Participant name", 100),
            age_group=_require_int(age_group, "Age group", minimum=1),
            city=_require_text(city, "City", 100),
            appearances=_require_int(appearances, "Number of appearances"),
        )
        if self.get(participant.reg_no) is not None:
            raise DuplicateKeyError(
                f"Participant with registration number {participant.reg_no} already exists."
            )
        self.db.execute(
            "INSERT INTO participants VALUES (?, ?, ?, ?, ?)",
            (
                participant.reg_no,
                participant.name,
                participant.age_group,
                participant.city,
                participant.appearances,
            ),
        )
        return participant

    def update(self, reg_no: int, **fields: str) -> None:
        existing = self.get(reg_no)
        if existing is None:
            raise ValidationError(f"Participant {reg_no} does not exist.")
        self.db.execute(
            """
            UPDATE participants
               SET name = ?, age_group = ?, city = ?, appearances = ?
             WHERE reg_no = ?
            """,
            (
                _require_text(fields.get("name", existing.name), "Participant name", 100),
                _require_int(fields.get("age_group", existing.age_group), "Age group", 1),
                _require_text(fields.get("city", existing.city), "City", 100),
                _require_int(
                    fields.get("appearances", existing.appearances),
                    "Number of appearances",
                ),
                reg_no,
            ),
        )

    def get(self, reg_no: int) -> Participant | None:
        row = self.db.query_one("SELECT * FROM participants WHERE reg_no = ?", (reg_no,))
        return Participant.from_row(row) if row else None

    def list_all(self) -> list[Participant]:
        rows = self.db.query("SELECT * FROM participants ORDER BY reg_no")
        return [Participant.from_row(r) for r in rows]

    def delete(self, reg_no: int) -> bool:
        return self.db.execute("DELETE FROM participants WHERE reg_no = ?", (reg_no,)) > 0

    def count(self) -> int:
        row = self.db.query_one("SELECT COUNT(*) FROM participants")
        return int(row[0]) if row else 0


class ScoreRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def record(
        self,
        reg_no: int | str,
        participant_name: str,
        score: int | str,
        total_correct: int | str,
        total_wrong: int | str,
        total_attempted: int | str,
    ) -> Score:
        entry = Score(
            reg_no=_require_int(reg_no, "Registration number", minimum=1),
            participant_name=_require_text(participant_name, "Participant name", 100),
            score=_require_int(score, "Score"),
            total_correct=_require_int(total_correct, "Total correct"),
            total_wrong=_require_int(total_wrong, "Total wrong"),
            total_attempted=_require_int(total_attempted, "Total attempted"),
        )
        if entry.total_correct + entry.total_wrong > entry.total_attempted:
            raise ValidationError("Correct + wrong answers cannot exceed total attempted.")
        # Upsert: recording a score for an existing reg_no replaces it,
        # matching how "scores update" behaved conceptually in the
        # original project (one score row per participant).
        self.db.execute("DELETE FROM scores WHERE reg_no = ?", (entry.reg_no,))
        self.db.execute(
            "INSERT INTO scores VALUES (?, ?, ?, ?, ?, ?)",
            (
                entry.reg_no,
                entry.participant_name,
                entry.score,
                entry.total_correct,
                entry.total_wrong,
                entry.total_attempted,
            ),
        )
        return entry

    def get(self, reg_no: int) -> Score | None:
        row = self.db.query_one("SELECT * FROM scores WHERE reg_no = ?", (reg_no,))
        return Score.from_row(row) if row else None

    def leaderboard(self) -> list[Score]:
        rows = self.db.query("SELECT * FROM scores ORDER BY score DESC, reg_no")
        return [Score.from_row(r) for r in rows]

    def delete(self, reg_no: int) -> bool:
        return self.db.execute("DELETE FROM scores WHERE reg_no = ?", (reg_no,)) > 0

    def count(self) -> int:
        row = self.db.query_one("SELECT COUNT(*) FROM scores")
        return int(row[0]) if row else 0

    def average_score(self) -> float:
        row = self.db.query_one("SELECT AVG(score) FROM scores")
        return round(float(row[0]), 1) if row and row[0] is not None else 0.0
