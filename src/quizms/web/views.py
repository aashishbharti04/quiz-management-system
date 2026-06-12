"""All dashboard routes.

A single blueprint keeps the route map easy to scan; repositories are
pulled from ``app.extensions`` so views stay free of connection logic.
"""

from __future__ import annotations

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..repositories import (
    ParticipantRepository,
    QuestionRepository,
    ScoreRepository,
    ValidationError,
)
from ..seed import seed_demo_data

bp = Blueprint("dashboard", __name__)


def _questions() -> QuestionRepository:
    return current_app.extensions["quizms_questions"]


def _participants() -> ParticipantRepository:
    return current_app.extensions["quizms_participants"]


def _scores() -> ScoreRepository:
    return current_app.extensions["quizms_scores"]


# -- dashboard ---------------------------------------------------------------


@bp.get("/")
def home():
    scores = _scores()
    return render_template(
        "dashboard.html",
        question_count=_questions().count(),
        participant_count=_participants().count(),
        score_count=scores.count(),
        average_score=scores.average_score(),
        leaderboard=scores.leaderboard()[:5],
        recent_questions=_questions().list_all()[-5:][::-1],
    )


@bp.post("/seed")
def seed():
    inserted = seed_demo_data(current_app.extensions["quizms_db"])
    flash(
        f"Demo data loaded: {inserted['questions']} questions, "
        f"{inserted['participants']} participants, {inserted['scores']} scores.",
        "success",
    )
    return redirect(url_for("dashboard.home"))


# -- questions ----------------------------------------------------------------


@bp.get("/questions")
def questions_list():
    return render_template("questions/list.html", questions=_questions().list_all())


@bp.route("/questions/add", methods=["GET", "POST"])
def questions_add():
    if request.method == "POST":
        try:
            question = _questions().add(
                question_no=request.form.get("question_no", ""),
                description=request.form.get("description", ""),
                option_a=request.form.get("option_a", ""),
                option_b=request.form.get("option_b", ""),
                option_c=request.form.get("option_c", ""),
                option_d=request.form.get("option_d", ""),
                answer=request.form.get("answer", ""),
            )
        except ValidationError as exc:
            flash(str(exc), "error")
            return render_template("questions/form.html", form=request.form), 400
        flash(f"Question #{question.question_no} added.", "success")
        return redirect(url_for("dashboard.questions_list"))
    return render_template("questions/form.html", form={})


@bp.route("/questions/<int:question_no>/edit", methods=["GET", "POST"])
def questions_edit(question_no: int):
    repo = _questions()
    question = repo.get(question_no)
    if question is None:
        flash(f"Question #{question_no} not found.", "error")
        return redirect(url_for("dashboard.questions_list"))
    if request.method == "POST":
        try:
            repo.update(
                question_no,
                description=request.form.get("description", ""),
                option_a=request.form.get("option_a", ""),
                option_b=request.form.get("option_b", ""),
                option_c=request.form.get("option_c", ""),
                option_d=request.form.get("option_d", ""),
                answer=request.form.get("answer", ""),
            )
        except ValidationError as exc:
            flash(str(exc), "error")
            return render_template("questions/form.html", form=request.form, question=question), 400
        flash(f"Question #{question_no} updated.", "success")
        return redirect(url_for("dashboard.questions_list"))
    form = {
        "question_no": question.question_no,
        "description": question.description,
        "option_a": question.option_a,
        "option_b": question.option_b,
        "option_c": question.option_c,
        "option_d": question.option_d,
        "answer": question.answer,
    }
    return render_template("questions/form.html", form=form, question=question)


@bp.post("/questions/<int:question_no>/delete")
def questions_delete(question_no: int):
    if _questions().delete(question_no):
        flash(f"Question #{question_no} deleted.", "success")
    else:
        flash(f"Question #{question_no} not found.", "error")
    return redirect(url_for("dashboard.questions_list"))


# -- participants ----------------------------------------------------------


@bp.get("/participants")
def participants_list():
    return render_template("participants/list.html", participants=_participants().list_all())


@bp.route("/participants/add", methods=["GET", "POST"])
def participants_add():
    if request.method == "POST":
        try:
            participant = _participants().add(
                reg_no=request.form.get("reg_no", ""),
                name=request.form.get("name", ""),
                age_group=request.form.get("age_group", ""),
                city=request.form.get("city", ""),
                appearances=request.form.get("appearances", "0"),
            )
        except ValidationError as exc:
            flash(str(exc), "error")
            return render_template("participants/form.html", form=request.form), 400
        flash(f"Participant {participant.name} registered.", "success")
        return redirect(url_for("dashboard.participants_list"))
    return render_template("participants/form.html", form={})


@bp.route("/participants/<int:reg_no>/edit", methods=["GET", "POST"])
def participants_edit(reg_no: int):
    repo = _participants()
    participant = repo.get(reg_no)
    if participant is None:
        flash(f"Participant {reg_no} not found.", "error")
        return redirect(url_for("dashboard.participants_list"))
    if request.method == "POST":
        try:
            repo.update(
                reg_no,
                name=request.form.get("name", ""),
                age_group=request.form.get("age_group", ""),
                city=request.form.get("city", ""),
                appearances=request.form.get("appearances", "0"),
            )
        except ValidationError as exc:
            flash(str(exc), "error")
            return render_template(
                "participants/form.html", form=request.form, participant=participant
            ), 400
        flash(f"Participant {reg_no} updated.", "success")
        return redirect(url_for("dashboard.participants_list"))
    form = {
        "reg_no": participant.reg_no,
        "name": participant.name,
        "age_group": participant.age_group,
        "city": participant.city,
        "appearances": participant.appearances,
    }
    return render_template("participants/form.html", form=form, participant=participant)


@bp.post("/participants/<int:reg_no>/delete")
def participants_delete(reg_no: int):
    if _participants().delete(reg_no):
        flash(f"Participant {reg_no} deleted.", "success")
    else:
        flash(f"Participant {reg_no} not found.", "error")
    return redirect(url_for("dashboard.participants_list"))


# -- scores ----------------------------------------------------------------


@bp.get("/scores")
def scores_list():
    return render_template("scores/list.html", scores=_scores().leaderboard())


@bp.route("/scores/add", methods=["GET", "POST"])
def scores_add():
    if request.method == "POST":
        try:
            entry = _scores().record(
                reg_no=request.form.get("reg_no", ""),
                participant_name=request.form.get("participant_name", ""),
                score=request.form.get("score", ""),
                total_correct=request.form.get("total_correct", ""),
                total_wrong=request.form.get("total_wrong", ""),
                total_attempted=request.form.get("total_attempted", ""),
            )
        except ValidationError as exc:
            flash(str(exc), "error")
            return render_template("scores/form.html", form=request.form), 400
        flash(f"Score for {entry.participant_name} recorded.", "success")
        return redirect(url_for("dashboard.scores_list"))
    return render_template("scores/form.html", form={}, participants=_participants().list_all())


@bp.post("/scores/<int:reg_no>/delete")
def scores_delete(reg_no: int):
    if _scores().delete(reg_no):
        flash(f"Score for participant {reg_no} deleted.", "success")
    else:
        flash(f"No score found for participant {reg_no}.", "error")
    return redirect(url_for("dashboard.scores_list"))


# -- take a quiz ----------------------------------------------------------


@bp.get("/quiz")
def quiz_take():
    return render_template("quiz/take.html", questions=_questions().list_all())


@bp.post("/quiz")
def quiz_submit():
    questions = _questions().list_all()
    if not questions:
        flash("Add some questions before taking a quiz.", "error")
        return redirect(url_for("dashboard.questions_list"))

    results = []
    correct = 0
    attempted = 0
    for question in questions:
        chosen = (request.form.get(f"q{question.question_no}") or "").upper() or None
        if chosen is not None:
            attempted += 1
            if chosen == question.answer:
                correct += 1
        results.append({"question": question, "chosen": chosen})

    score = round(correct / len(questions) * 100)
    return render_template(
        "quiz/result.html",
        results=results,
        correct=correct,
        wrong=attempted - correct,
        attempted=attempted,
        total=len(questions),
        score=score,
    )
