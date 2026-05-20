from __future__ import annotations

import pytest

from easy_social.extensions import db
from easy_social.models import User

from conftest import register

pytestmark = pytest.mark.integration


def test_register_requires_captcha(client, app):
    response = client.post(
        "/auth/register",
        data={
            "username": "nocaptcha",
            "email": "nocaptcha@example.com",
            "password": "password",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Captcha" in response.data
    with app.app_context():
        assert User.query.filter_by(username="nocaptcha").first() is None


def test_register_rejects_incorrect_captcha(client, app):
    client.get("/auth/captcha")
    response = client.post(
        "/auth/register",
        data={
            "username": "badcaptcha",
            "email": "badcaptcha@example.com",
            "password": "password",
            "captcha": "WRONG1",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Incorrect captcha" in response.data
    with app.app_context():
        assert User.query.filter_by(username="badcaptcha").first() is None


def test_register_accepts_correct_captcha(client, app):
    response = register(client, "captchatest")

    assert response.status_code == 200
    assert b"Feed" in response.data
    with app.app_context():
        user = User.query.filter_by(username="captchatest").one()
        assert user.email == "captchatest@example.com"


def test_login_does_not_require_captcha(client):
    register(client, "loginonly")
    response = client.post(
        "/auth/login",
        data={"username_or_email": "loginonly", "password": "password"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Feed" in response.data


def test_captcha_endpoint_returns_png(client):
    response = client.get("/auth/captcha")

    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert response.data.startswith(b"\x89PNG\r\n\x1a\n")
    assert response.headers["Cache-Control"] == "no-store, no-cache, must-revalidate, max-age=0"
