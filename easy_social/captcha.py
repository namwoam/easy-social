from __future__ import annotations

import random
from datetime import datetime, timezone
from io import BytesIO

from flask import Flask, session

CAPTCHA_SESSION_KEY = "captcha_answer"
CAPTCHA_ISSUED_AT_KEY = "captcha_issued_at"
CAPTCHA_CHARSET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_code(length: int) -> str:
    if length < 1:
        raise ValueError("CAPTCHA length must be at least 1.")
    return "".join(random.choices(CAPTCHA_CHARSET, k=length))


def issue_captcha(app: Flask) -> str:
    test_answer = app.config.get("CAPTCHA_TEST_ANSWER")
    if test_answer:
        code = str(test_answer).strip().upper()
    else:
        code = generate_code(app.config.get("CAPTCHA_LENGTH", 6))

    session[CAPTCHA_SESSION_KEY] = code
    session[CAPTCHA_ISSUED_AT_KEY] = datetime.now(timezone.utc).timestamp()
    return code


def clear_captcha() -> None:
    session.pop(CAPTCHA_SESSION_KEY, None)
    session.pop(CAPTCHA_ISSUED_AT_KEY, None)


def _is_expired(app: Flask) -> bool:
    issued_at = session.get(CAPTCHA_ISSUED_AT_KEY)
    if issued_at is None:
        return True
    ttl = app.config.get("CAPTCHA_TTL_SECONDS", 600)
    return datetime.now(timezone.utc).timestamp() - float(issued_at) > ttl


def validate_captcha(app: Flask, submission: str) -> str | None:
    if _is_expired(app):
        clear_captcha()
        return "Captcha expired. Please refresh and try again."

    expected = session.get(CAPTCHA_SESSION_KEY)
    if not expected:
        return "Captcha expired. Please refresh and try again."

    provided = submission.strip().upper()
    clear_captcha()

    if not provided:
        return "Captcha is required."
    if provided != expected:
        return "Incorrect captcha. Please try again."
    return None


def render_captcha_image(code: str) -> bytes:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise RuntimeError("Install Pillow to render captcha images.") from exc

    width, height = 200, 70
    image = Image.new("RGB", (width, height), color=(247, 247, 244))
    draw = ImageDraw.Draw(image)

    for _ in range(6):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line((x1, y1, x2, y2), fill=(180, 190, 200), width=1)

    font = ImageFont.load_default()
    spacing = width // (len(code) + 1)
    for index, character in enumerate(code):
        x = spacing * (index + 1) - 6
        y = random.randint(18, 28)
        draw.text((x, y), character, fill=(17, 35, 43), font=font)

    for _ in range(40):
        draw.point(
            (random.randint(0, width - 1), random.randint(0, height - 1)),
            fill=(100, 120, 130),
        )

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
