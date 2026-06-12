"""Interactive command-line interface.

Preserves the workflow of the original console script (add questions,
register participants, record scores, display data) while adding input
validation, listing, deletion, and demo seeding. Run with:

    python -m quizms.cli
"""

from __future__ import annotations

import sys

from .db import Database
from .models import Question
from .repositories import (
    ParticipantRepository,
    QuestionRepository,
    ScoreRepository,
    ValidationError,
)
from .seed import seed_demo_data

_MENU = """
==============================
  QUIZ SOFTWARE MANAGEMENT
==============================
 1. Add a question
 2. Register a participant
 3. Record / update a score
 4. Display all questions
 5. Display all participants
 6. Display leaderboard
 7. Delete a record
 8. Seed demo data
 9. Exit
"""


def _prompt(label: str) -> str:
    try:
        return input(f"{label}: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        sys.exit(0)


def _print_question(question: Question) -> None:
    print(f"\nQ{question.question_no}. {question.description}")
    for letter, text in question.options.items():
        marker = "*" if letter == question.answer else " "
        print(f"   {marker} {letter}) {text}")


def _add_question(repo: QuestionRepository) -> None:
    question = repo.add(
        question_no=_prompt("Question number"),
        description=_prompt("Question description"),
        option_a=_prompt("Option A"),
        option_b=_prompt("Option B"),
        option_c=_prompt("Option C"),
        option_d=_prompt("Option D"),
        answer=_prompt("Correct answer (A/B/C/D)"),
    )
    print(f"Question #{question.question_no} saved.")


def _add_participant(repo: ParticipantRepository) -> None:
    participant = repo.add(
        reg_no=_prompt("Registration number"),
        name=_prompt("Participant name"),
        age_group=_prompt("Age group"),
        city=_prompt("City"),
        appearances=_prompt("Number of appearances made"),
    )
    print(f"Participant {participant.name} (#{participant.reg_no}) registered.")


def _record_score(repo: ScoreRepository) -> None:
    entry = repo.record(
        reg_no=_prompt("Registration number"),
        participant_name=_prompt("Participant name"),
        score=_prompt("Score"),
        total_correct=_prompt("Total correct answers"),
        total_wrong=_prompt("Total wrong answers"),
        total_attempted=_prompt("Total attempted questions"),
    )
    print(f"Score for {entry.participant_name} recorded ({entry.score} points).")


def _display_questions(repo: QuestionRepository) -> None:
    questions = repo.list_all()
    if not questions:
        print("No questions yet. Add one with option 1.")
        return
    for question in questions:
        _print_question(question)


def _display_participants(repo: ParticipantRepository) -> None:
    participants = repo.list_all()
    if not participants:
        print("No participants yet. Register one with option 2.")
        return
    print(f"\n{'Reg No':>7}  {'Name':<24} {'Age':>4}  {'City':<16} Appearances")
    for p in participants:
        print(f"{p.reg_no:>7}  {p.name:<24} {p.age_group:>4}  {p.city:<16} {p.appearances}")


def _display_leaderboard(repo: ScoreRepository) -> None:
    entries = repo.leaderboard()
    if not entries:
        print("No scores recorded yet. Record one with option 3.")
        return
    print(f"\n{'Rank':>4}  {'Name':<24} {'Score':>6}  {'Correct':>7}  {'Wrong':>5}  Accuracy")
    for rank, s in enumerate(entries, start=1):
        print(
            f"{rank:>4}  {s.participant_name:<24} {s.score:>6}  "
            f"{s.total_correct:>7}  {s.total_wrong:>5}  {s.accuracy}%"
        )


def _delete_record(
    questions: QuestionRepository,
    participants: ParticipantRepository,
    scores: ScoreRepository,
) -> None:
    kind = _prompt("Delete from (question/participant/score)").lower()
    key = _prompt("Record number")
    repo = {"question": questions, "participant": participants, "score": scores}.get(kind)
    if repo is None:
        print("Unknown record type. Use question, participant, or score.")
        return
    try:
        key_int = int(key)
    except ValueError:
        print("Record number must be a whole number.")
        return
    print("Deleted." if repo.delete(key_int) else "No matching record found.")


def main() -> None:
    db = Database()
    db.init_schema()
    questions = QuestionRepository(db)
    participants = ParticipantRepository(db)
    scores = ScoreRepository(db)

    actions = {
        "1": lambda: _add_question(questions),
        "2": lambda: _add_participant(participants),
        "3": lambda: _record_score(scores),
        "4": lambda: _display_questions(questions),
        "5": lambda: _display_participants(participants),
        "6": lambda: _display_leaderboard(scores),
        "7": lambda: _delete_record(questions, participants, scores),
        "8": lambda: print("Seeded:", seed_demo_data(db)),
    }

    while True:
        print(_MENU)
        choice = _prompt("Enter your choice")
        if choice == "9":
            print("Goodbye!")
            return
        action = actions.get(choice)
        if action is None:
            print("Please choose a number between 1 and 9.")
            continue
        try:
            action()
        except ValidationError as exc:
            print(f"Invalid input: {exc}")


if __name__ == "__main__":
    main()
