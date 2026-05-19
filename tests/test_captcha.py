from __future__ import annotations

import pytest

from easy_social.captcha import (
    CAPTCHA_CHARSET,
    CAPTCHA_LENGTH,
    CAPTCHA_SESSION_KEY,
    generate_code,
    render_image,
    store_code,
    validate_captcha,
)

pytestmark = pytest.mark.unit


def test_generate_code_honors_fixed_value(app):
    with app.app_context():
        app.config["CAPTCHA_FIXED_CODE"] = "fixed"
        assert generate_code() == "FIXED"


def test_generate_code_length_and_charset(app):
    app.config.pop("CAPTCHA_FIXED_CODE", None)
    with app.app_context():
        code = generate_code()
        assert len(code) == CAPTCHA_LENGTH
        assert set(code) <= set(CAPTCHA_CHARSET)


def test_validate_captcha_is_case_insensitive(app):
    with app.app_context():
        with app.test_request_context():
            store_code("Ab12C")
            assert validate_captcha("ab12c") is True


def test_validate_captcha_consumes_session(app):
    with app.app_context():
        with app.test_request_context():
            store_code("ABCDE")
            assert validate_captcha("ABCDE") is True
            assert validate_captcha("ABCDE") is False


def test_validate_captcha_rejects_blank_input(app):
    with app.app_context():
        with app.test_request_context():
            store_code("ABCDE")
            assert validate_captcha("") is False
            assert validate_captcha(None) is False


def test_render_image_returns_png_bytes():
    payload = render_image("AB12C")
    assert payload.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(payload) > 100
