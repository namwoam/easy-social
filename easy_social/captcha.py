from __future__ import annotations

import logging

import requests
from flask import current_app

logger = logging.getLogger(__name__)


def verify_recaptcha(token: str) -> tuple[bool, str]:
    """
    Verify a reCAPTCHA v2 token with Google's verification API.

    Args:
        token: The reCAPTCHA token from the client-side response

    Returns:
        A tuple of (is_valid: bool, error_message: str)
        If successful, error_message will be empty
    """
    if not token:
        return False, "CAPTCHA token is missing."

    secret_key = current_app.config.get("RECAPTCHA_SECRET_KEY")
    if not secret_key:
        return False, "reCAPTCHA is not configured on the server."

    try:
        response = requests.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret_key, "response": token},
            timeout=5,
        )
        response.raise_for_status()
        result = response.json()

        if result.get("success"):
            return True, ""

        error_codes = result.get("error-codes", [])
        if error_codes:
            logger.warning("reCAPTCHA verification failed: %s", ", ".join(error_codes))
        else:
            logger.warning("reCAPTCHA verification failed: no error codes provided")
        return False, "CAPTCHA verification failed. Please try again."
    except requests.RequestException as e:
        logger.error("reCAPTCHA request failed: %s", e)
        return False, "Could not verify CAPTCHA. Please try again later."
