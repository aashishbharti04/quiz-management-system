"""Integration tests for the Flask dashboard."""

from __future__ import annotations


class TestPages:
    def test_dashboard_renders(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert b"Dashboard" in response.data

    def test_all_pages_render_when_empty(self, client):
        for path in (
            "/",
            "/questions",
            "/participants",
            "/scores",
            "/quiz",
            "/questions/add",
            "/participants/add",
            "/scores/add",
        ):
            assert client.get(path).status_code == 200, path

    def test_404_page(self, client):
        response = client.get("/no-such-page")
        assert response.status_code == 404
        assert b"Page not found" in response.data

    def test_footer_links_present(self, client):
        html = client.get("/").data.decode()
        for needle in (
            "aashish@marketdoctorsonline.com",
            "linkedin.com/in/aashana1012",
            "github.com/aashishbharti04",
            "youtube.com/@CodeWithAsur",
            "instagram.com/asurwave1012",
        ):
            assert needle in html

    def test_security_headers(self, client):
        response = client.get("/")
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert "Content-Security-Policy" in response.headers


class TestCsrf:
    def test_post_without_token_is_rejected(self, client):
        response = client.post("/questions/add", data={"question_no": "1"})
        assert response.status_code == 403

    def test_post_with_token_is_accepted(self, csrf_client):
        response = csrf_client.post_form("/seed")
        assert response.status_code == 302


class TestQuestionFlow:
    QUESTION = {
        "question_no": "1",
        "description": "What is 2 + 2?",
        "option_a": "3",
        "option_b": "4",
        "option_c": "5",
        "option_d": "22",
        "answer": "B",
    }

    def test_add_question(self, csrf_client):
        response = csrf_client.post_form("/questions/add", self.QUESTION, follow_redirects=True)
        assert response.status_code == 200
        assert b"What is 2 + 2?" in response.data

    def test_invalid_question_shows_error(self, csrf_client):
        response = csrf_client.post_form("/questions/add", {**self.QUESTION, "answer": "Z"})
        assert response.status_code == 400
        assert b"Answer must be one of" in response.data

    def test_edit_and_delete(self, csrf_client):
        csrf_client.post_form("/questions/add", self.QUESTION)
        response = csrf_client.post_form(
            "/questions/1/edit",
            {**self.QUESTION, "description": "Edited question?"},
            follow_redirects=True,
        )
        assert b"Edited question?" in response.data
        response = csrf_client.post_form("/questions/1/delete", follow_redirects=True)
        assert b"deleted" in response.data


class TestQuizFlow:
    def test_take_and_submit_quiz(self, csrf_client):
        csrf_client.post_form("/seed")
        page = csrf_client.get("/quiz")
        assert page.status_code == 200
        result = csrf_client.post_form("/quiz", {"q1": "B", "q2": "A"})
        assert result.status_code == 200
        assert b"You scored" in result.data

    def test_participant_and_score_flow(self, csrf_client):
        csrf_client.post_form(
            "/participants/add",
            {
                "reg_no": "201",
                "name": "Test User",
                "age_group": "16",
                "city": "Delhi",
                "appearances": "1",
            },
            follow_redirects=True,
        )
        response = csrf_client.post_form(
            "/scores/add",
            {
                "reg_no": "201",
                "participant_name": "Test User",
                "score": "75",
                "total_correct": "7",
                "total_wrong": "3",
                "total_attempted": "10",
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Test User" in response.data
