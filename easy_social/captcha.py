from __future__ import annotations

import requests
from flask import current_app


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
            # Optionally check the score for reCAPTCHA v3
            # For v2 (checkbox), we just need success to be True
            return True, ""
        else:
            error_codes = result.get("error-codes", [])
            error_message = "CAPTCHA verification failed."
            if error_codes:
                error_message += f" Error: {', '.join(error_codes)}"
            return False, error_message
    except Exception as e:
        return False, f"Failed to verify CAPTCHA: {str(e)}"
