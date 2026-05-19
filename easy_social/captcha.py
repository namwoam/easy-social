from __future__ import annotations

import random
import secrets
import string
from io import BytesIO

from flask import current_app, session

CAPTCHA_SESSION_KEY = "captcha_code"
CAPTCHA_LENGTH = 5
CAPTCHA_CHARSET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_code() -> str:
    fixed = current_app.config.get("CAPTCHA_FIXED_CODE")
    if fixed:
        return str(fixed).upper()[:CAPTCHA_LENGTH]
    return "".join(
        secrets.choice(CAPTCHA_CHARSET) for _ in range(CAPTCHA_LENGTH)
    )


def store_code(code: str) -> None:
    session[CAPTCHA_SESSION_KEY] = code.upper()


def peek_code() -> str | None:
    return session.get(CAPTCHA_SESSION_KEY)


def validate_captcha(user_input: str | None) -> bool:
    expected = session.pop(CAPTCHA_SESSION_KEY, None)
    if not expected or not user_input:
        return False
    provided = user_input.strip().upper()
    return secrets.compare_digest(expected, provided)


def render_image(code: str) -> bytes:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise RuntimeError("Install Pillow to render captcha images.") from exc

    width, height = 180, 64
    image = Image.new("RGB", (width, height), color=(247, 247, 244))
    draw = ImageDraw.Draw(image)

    for _ in range(6):
        start = (random.randint(0, width), random.randint(0, height))
        end = (random.randint(0, width), random.randint(0, height))
        draw.line([start, end], fill=(17, 122, 139), width=1)

    for _ in range(40):
        draw.point(
            (random.randint(0, width - 1), random.randint(0, height - 1)),
            fill=(100, 112, 125),
        )

    try:
        font = ImageFont.truetype("arial.ttf", 34)
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), code, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = ((width - text_width) / 2, (height - text_height) / 2 - 2)
    draw.text(position, code, fill=(28, 35, 43), font=font)

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()
