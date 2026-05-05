from __future__ import annotations
from unittest.mock import MagicMock, patch
import pytest
import requests
from easy_social.captcha import verify_recaptcha

class TestVerifyRecaptcha:
    """Unit tests for the verify_recaptcha function"""

    pytestmark = pytest.mark.unit

    def test_verify_recaptcha_missing_token(self, app):
        """Test that missing token returns False"""
        with app.app_context():
            is_valid, error_message = verify_recaptcha("")
            assert not is_valid
            assert "token is missing" in error_message.lower()

    def test_verify_recaptcha_no_config(self, app):
        """Test that missing RECAPTCHA_SECRET_KEY returns False"""
        with app.app_context():
            app.config["RECAPTCHA_SECRET_KEY"] = None
            is_valid, error_message = verify_recaptcha("some-token")
            assert not is_valid
            assert "not configured" in error_message.lower()

    @patch("easy_social.captcha.requests.post")
    def test_verify_recaptcha_success(self, mock_post, app):
        """Test successful CAPTCHA verification"""
        with app.app_context():
            app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

            # Mock successful response
            mock_response = MagicMock()
            mock_response.json.return_value = {"success": True}
            mock_post.return_value = mock_response

            is_valid, error_message = verify_recaptcha("valid-token")

            assert is_valid
            assert error_message == ""
            mock_post.assert_called_once()

    @patch("easy_social.captcha.requests.post")
    def test_verify_recaptcha_failure(self, mock_post, app):
        """Test failed CAPTCHA verification"""
        with app.app_context():
            app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

            # Mock failed response
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "success": False,
                "error-codes": ["invalid-input-response", "timeout-or-duplicate"],
            }
            mock_post.return_value = mock_response

            is_valid, error_message = verify_recaptcha("invalid-token")

            assert not is_valid
            assert "verification failed" in error_message.lower()

    @patch("easy_social.captcha.requests.post")
    def test_verify_recaptcha_network_error(self, mock_post, app):
        """Test network error during verification"""
        with app.app_context():
            app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

            # Mock network error
            mock_post.side_effect = requests.RequestException("Network error")

            is_valid, error_message = verify_recaptcha("some-token")

            assert not is_valid
            assert "verify CAPTCHA" in error_message.lower() or "try again" in error_message.lower()

class TestCaptchaIntegration:
    """Integration tests for CAPTCHA in registration"""

    pytestmark = pytest.mark.integration

    @patch("easy_social.captcha.requests.post")
    def test_register_with_valid_captcha(self, mock_post, client, app):
        """Test successful registration with valid CAPTCHA"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        response = client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test@example.com",
                "password": "password123",
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Should redirect to feed after successful registration
        assert response.status_code == 200
        assert b"Feed" in response.data  # Check for Feed page title

    @patch("easy_social.captcha.requests.post")
    def test_register_without_captcha_fails(self, mock_post, client, app):
        """Test that registration fails without CAPTCHA token"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        response = client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test@example.com",
                "password": "password123",
                # Missing g-recaptcha-response
            },
            follow_redirects=True,
        )

        # Should show error and stay on register page
        assert b"CAPTCHA" in response.data or b"captcha" in response.data.lower()

    @patch("easy_social.captcha.requests.post")
    def test_register_with_invalid_captcha_fails(self, mock_post, client, app):
        """Test that registration fails with invalid CAPTCHA"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock failed CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": False, "error-codes": ["invalid-input-response"]}
        mock_post.return_value = mock_response

        response = client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test@example.com",
                "password": "password123",
                "g-recaptcha-response": "invalid-captcha-token",
            },
            follow_redirects=True,
        )

        # Should show error message
        assert b"verification failed" in response.data or b"CAPTCHA" in response.data

    @patch("easy_social.captcha.requests.post")
    def test_register_with_valid_captcha_but_duplicate_username(self, mock_post, client, app):
        """Test that duplicate username error still applies after CAPTCHA"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        # Create first user
        client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test1@example.com",
                "password": "password123",
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Logout first user
        client.post("/auth/logout")

        # Try to create user with same username
        response = client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test2@example.com",
                "password": "password123",
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Should show error about username being taken
        assert b"already taken" in response.data

    @patch("easy_social.captcha.requests.post")
    def test_register_with_valid_captcha_but_missing_password(self, mock_post, client, app):
        """Test that other validation errors still apply after CAPTCHA"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        response = client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test@example.com",
                "password": "",  # Missing password
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Should show error about missing password
        assert b"required" in response.data
