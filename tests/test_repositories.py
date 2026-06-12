"""Unit tests for the repository layer (validation + CRUD)."""

from __future__ import annotations

import pytest

from quizms.repositories import DuplicateKeyError, ValidationError
from quizms.seed import seed_demo_data

QUESTION = dict(
    question_no=1,
    description="What is 2 + 2?",
    option_a="3",
    option_b="4",
    option_c="5",
    option_d="22",
    answer="b",
)


class TestQuestions:
    def test_add_and_get(self, questions):
        added = questions.add(**QUESTION)
        assert added.answer == "B"  # normalized to uppercase
        fetched = questions.get(1)
        assert fetched is not None
        assert fetched.description == "What is 2 + 2?"
        assert fetched.options["B"] == "4"

    def test_duplicate_rejected(self, questions):
        questions.add(**QUESTION)
        with pytest.raises(DuplicateKeyError):
            questions.add(**QUESTION)

    def test_invalid_answer_rejected(self, questions):
        with pytest.raises(ValidationError, match="A, B, C or D"):
            questions.add(**{**QUESTION, "answer": "E"})

    def test_blank_description_rejected(self, questions):
        with pytest.raises(ValidationError, match="required"):
            questions.add(**{**QUESTION, "description": "   "})

    def test_sql_injection_is_stored_as_text(self, questions):
        hostile = "x'); DROP TABLE questions; --"
        questions.add(**{**QUESTION, "description": hostile})
        assert questions.get(1).description == hostile
        assert questions.count() == 1  # table still exists and intact

    def test_update(self, questions):
        questions.add(**QUESTION)
        questions.update(1, description="Updated?", answer="c")
        updated = questions.get(1)
        assert updated.description == "Updated?"
        assert updated.answer == "C"
        assert updated.option_a == "3"  # untouched fields preserved

    def test_delete(self, questions):
        questions.add(**QUESTION)
        assert questions.delete(1) is True
        assert questions.get(1) is None
        assert questions.delete(1) is False


class TestParticipants:
    def test_add_list_delete(self, participants):
        participants.add(101, "Asha", 16, "Delhi", 2)
        participants.add(102, "Ravi", 17, "Pune", 0)
        assert [p.name for p in participants.list_all()] == ["Asha", "Ravi"]
        assert participants.delete(101) is True
        assert participants.count() == 1

    def test_duplicate_reg_no_rejected(self, participants):
        participants.add(101, "Asha", 16, "Delhi", 2)
        with pytest.raises(DuplicateKeyError):
            participants.add(101, "Other", 18, "Goa", 0)

    def test_non_numeric_reg_no_rejected(self, participants):
        with pytest.raises(ValidationError, match="whole number"):
            participants.add("abc", "Asha", 16, "Delhi", 0)

    def test_update(self, participants):
        participants.add(101, "Asha", 16, "Delhi", 2)
        participants.update(101, city="Mumbai")
        assert participants.get(101).city == "Mumbai"


class TestScores:
    def test_record_and_leaderboard_order(self, scores):
        scores.record(101, "Asha", 70, 7, 3, 10)
        scores.record(102, "Ravi", 90, 9, 1, 10)
        board = scores.leaderboard()
        assert [s.participant_name for s in board] == ["Ravi", "Asha"]
        assert board[0].accuracy == 90.0

    def test_re_record_replaces_existing(self, scores):
        scores.record(101, "Asha", 70, 7, 3, 10)
        scores.record(101, "Asha", 80, 8, 2, 10)
        assert scores.count() == 1
        assert scores.get(101).score == 80

    def test_inconsistent_totals_rejected(self, scores):
        with pytest.raises(ValidationError, match="cannot exceed"):
            scores.record(101, "Asha", 50, 9, 9, 10)

    def test_average(self, scores):
        assert scores.average_score() == 0.0
        scores.record(101, "Asha", 60, 6, 4, 10)
        scores.record(102, "Ravi", 80, 8, 2, 10)
        assert scores.average_score() == 70.0


def test_seed_is_idempotent(db):
    first = seed_demo_data(db)
    second = seed_demo_data(db)
    assert first["questions"] > 0
    assert second == {"questions": 0, "participants": 0, "scores": 0}
