"""Typed domain models shared by the CLI, web UI, and repositories."""

from __future__ import annotations

from dataclasses import dataclass

VALID_ANSWERS = ("A", "B", "C", "D")


@dataclass(frozen=True)
class Question:
    question_no: int
    description: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    answer: str  # one of VALID_ANSWERS

    @property
    def options(self) -> dict[str, str]:
        return {
            "A": self.option_a,
            "B": self.option_b,
            "C": self.option_c,
            "D": self.option_d,
        }

    @classmethod
    def from_row(cls, row: tuple) -> Question:
        return cls(
            question_no=int(row[0]),
            description=row[1],
            option_a=row[2],
            option_b=row[3],
            option_c=row[4],
            option_d=row[5],
            answer=str(row[6]).upper(),
        )


@dataclass(frozen=True)
class Participant:
    reg_no: int
    name: str
    age_group: int
    city: str
    appearances: int

    @classmethod
    def from_row(cls, row: tuple) -> Participant:
        return cls(
            reg_no=int(row[0]),
            name=row[1],
            age_group=int(row[2]),
            city=row[3],
            appearances=int(row[4]),
        )


@dataclass(frozen=True)
class Score:
    reg_no: int
    participant_name: str
    score: int
    total_correct: int
    total_wrong: int
    total_attempted: int

    @property
    def accuracy(self) -> float:
        """Percentage of attempted questions answered correctly."""
        if self.total_attempted <= 0:
            return 0.0
        return round(self.total_correct / self.total_attempted * 100, 1)

    @classmethod
    def from_row(cls, row: tuple) -> Score:
        return cls(
            reg_no=int(row[0]),
            participant_name=row[1],
            score=int(row[2]),
            total_correct=int(row[3]),
            total_wrong=int(row[4]),
            total_attempted=int(row[5]),
        )
