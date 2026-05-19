from __future__ import annotations

import pytest

from easy_social.extensions import db
from easy_social.models import User

from conftest import register

pytestmark = pytest.mark.integration


def test_register_page_shows_captcha(client):
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert b'name="captcha"' in response.data
    assert b"/auth/captcha.png" in response.data


def test_captcha_image_endpoint_sets_session(client):
    response = client.get("/auth/captcha.png")
    assert response.status_code == 200
    assert response.mimetype == "image/png"

    with client.session_transaction() as session:
        assert session.get("captcha_code") == "ABCDE"


def test_register_rejects_invalid_captcha(client, app):
    client.get("/auth/captcha.png")
    response = client.post(
        "/auth/register",
        data={
            "username": "bot",
            "email": "bot@example.com",
            "password": "password",
            "captcha": "WRONG",
        },
        follow_redirects=True,
    )

    assert b"verification code is incorrect" in response.data.lower()
    with app.app_context():
        assert User.query.filter_by(username="bot").count() == 0


def test_register_rejects_missing_captcha_session(client, app):
    response = client.post(
        "/auth/register",
        data={
            "username": "bot",
            "email": "bot@example.com",
            "password": "password",
            "captcha": "ABCDE",
        },
        follow_redirects=True,
    )

    assert b"verification code is incorrect" in response.data.lower()
    with app.app_context():
        assert User.query.filter_by(username="bot").count() == 0


def test_register_succeeds_with_valid_captcha(client, app):
    response = register(client, "captcha_user")

    assert response.status_code == 200
    assert b"Feed" in response.data
    with app.app_context():
        assert User.query.filter_by(username="captcha_user").count() == 1
