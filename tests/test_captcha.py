from __future__ import annotations

import time

import pytest
from flask import session

from easy_social.captcha import (
    CAPTCHA_SESSION_KEY,
    clear_captcha,
    generate_code,
    issue_captcha,
    render_captcha_image,
    validate_captcha,
)

pytestmark = pytest.mark.unit


def test_generate_code_uses_expected_length_and_charset():
    code = generate_code(6)
    assert len(code) == 6
    assert code.isalnum()


def test_render_captcha_image_returns_png_bytes():
    payload = render_captcha_image("ABC123")
    assert payload.startswith(b"\x89PNG\r\n\x1a\n")


def test_issue_and_validate_captcha_success(app):
    with app.test_request_context():
        issue_captcha(app)
        assert validate_captcha(app, "abcdef") is None
        assert CAPTCHA_SESSION_KEY not in session


def test_validate_captcha_rejects_wrong_answer(app):
    with app.test_request_context():
        issue_captcha(app)
        error = validate_captcha(app, "WRONG1")

    assert error == "Incorrect captcha. Please try again."


def test_validate_captcha_requires_submission(app):
    with app.test_request_context():
        issue_captcha(app)
        error = validate_captcha(app, "   ")

    assert error == "Captcha is required."


def test_validate_captcha_rejects_missing_session(app):
    with app.test_request_context():
        clear_captcha()
        error = validate_captcha(app, "ABCDEF")

    assert "expired" in error.lower()


def test_validate_captcha_rejects_expired_code(app):
    with app.test_request_context():
        issue_captcha(app)
        session["captcha_issued_at"] = time.time() - 9999
        error = validate_captcha(app, "ABCDEF")

    assert "expired" in error.lower()
