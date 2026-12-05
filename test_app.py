"""Test the functionality of Premier League Hub."""

from fastapi.testclient import TestClient
from app import create_app


def test_signup_login_post(tmp_path):
    app = create_app(tmp_path / "test.db")

    with TestClient(app) as client:
        client.post("/create_user", data={
            "username": "SpursFan",
            "password": "football123",
            "confirm": "football123"
        })

        client.post("/login", data={
            "username": "SpursFan",
            "password": "football123"
        })

        client.post("/create_message", data={
            "message": "Come on you Spurs!"
        })

        response = client.get("/")

        assert response.status_code == 200
        articles = response.text.split("<article ")

        assert any(
            "Come on you Spurs!" in article and "@SpursFan" in article
            for article in articles
        )


def test_rejected_requests(tmp_path):
    app = create_app(tmp_path / "test.db")

    with TestClient(app) as client:
        client.post("/create_user", data={
            "username": "TestFan",
            "password": "football123",
            "confirm": "football123"
        })

        client.post("/login", data={
            "username": "TestFan",
            "password": "wrongpassword"
        })

        assert client.cookies.get("session") is None

        response = client.post("/create_message", data={
            "message": "This post should not appear."
        }, follow_redirects=False)

        assert response.status_code == 303
        assert response.headers["location"] == "/login"

        response = client.get("/")

        assert "This post should not appear." not in response.text


def test_sql_injection(tmp_path):
    app = create_app(tmp_path / "test.db")

    with TestClient(app) as client:
        client.post("/create_user", data={
            "username": "TestFan",
            "password": "football123",
            "confirm": "football123"
        })

        client.post("/login", data={
            "username": "TestFan",
            "password": "' OR 1=1 --"
        })

        assert client.cookies.get("session") is None

        client.post("/login", data={
            "username": "TestFan",
            "password": "football123"
        })

        assert client.cookies.get("session") is not None

        response = client.get("/create_message")

        assert response.status_code == 200
        assert 'name="message"' in response.text
