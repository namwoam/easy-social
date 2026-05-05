from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from easy_social.models import User

pytestmark = pytest.mark.e2e


class TestRegistrationE2E:
    """End-to-end tests for the registration flow with CAPTCHA"""

    @patch("easy_social.captcha.requests.post")
    def test_complete_registration_flow_with_captcha(self, mock_post, client, app):
        """Test the complete registration flow from form to database"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        # Step 1: Access registration page
        response = client.get("/auth/register")
        assert response.status_code == 200
        assert b"Create account" in response.data

        # Step 2: Submit registration form with valid CAPTCHA
        response = client.post(
            "/auth/register",
            data={
                "username": "john_doe",
                "email": "john@example.com",
                "password": "secure_password_123",
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Step 3: Verify redirection to feed
        assert response.status_code == 200

        # Step 4: Verify user was created in database
        with app.app_context():
            user = User.query.filter_by(username="john_doe").first()
            assert user is not None
            assert user.email == "john@example.com"
            assert user.check_password("secure_password_123")

    @patch("easy_social.captcha.requests.post")
    def test_registration_and_immediate_login(self, mock_post, client, app):
        """Test registration followed by immediate login"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        # Register new user
        client.post(
            "/auth/register",
            data={
                "username": "alice",
                "email": "alice@example.com",
                "password": "password_alice",
                "g-recaptcha-response": "valid-captcha-token",
            },
            follow_redirects=True,
        )

        # Logout
        client.post("/auth/logout", follow_redirects=True)

        # Login with registered credentials
        response = client.post(
            "/auth/login",
            data={"username_or_email": "alice", "password": "password_alice"},
            follow_redirects=True,
        )

        assert response.status_code == 200

    @patch("easy_social.captcha.requests.post")
    def test_multiple_users_registration_with_captcha(self, mock_post, client, app):
        """Test registration of multiple users each requiring CAPTCHA"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        users = [
            ("user1", "user1@example.com", "pass1"),
            ("user2", "user2@example.com", "pass2"),
            ("user3", "user3@example.com", "pass3"),
        ]

        for username, email, password in users:
            # Logout if logged in
            client.post("/auth/logout", follow_redirects=True)

            # Register user
            response = client.post(
                "/auth/register",
                data={
                    "username": username,
                    "email": email,
                    "password": password,
                    "g-recaptcha-response": "valid-captcha-token",
                },
                follow_redirects=True,
            )
            assert response.status_code == 200

        # Verify all users exist in database
        with app.app_context():
            for username, email, password in users:
                user = User.query.filter_by(username=username).first()
                assert user is not None
                assert user.email == email
                assert user.check_password(password)

    @patch("easy_social.captcha.requests.post")
    def test_captcha_verification_called_on_registration(self, mock_post, client, app):
        """Test that CAPTCHA verification is actually called"""
        app.config["RECAPTCHA_SECRET_KEY"] = "test-secret-key"

        # Mock successful CAPTCHA response
        mock_response = MagicMock()
        mock_response.json.return_value = {"success": True}
        mock_post.return_value = mock_response

        # Register user
        client.post(
            "/auth/register",
            data={
                "username": "testuser",
                "email": "test@example.com",
                "password": "password",
                "g-recaptcha-response": "test-token-12345",
            },
        )

        # Verify that CAPTCHA verification was called with correct parameters
        assert mock_post.called
        call_args = mock_post.call_args
        args = call_args.args
        kwargs = call_args.kwargs

        assert args[0] == "https://www.google.com/recaptcha/api/siteverify"

        # Verify the secret key and token were passed in the request payload
        data = kwargs["data"]
        assert data["secret"] == "test-secret-key"
        assert data["response"] == "test-token-12345"
        assert kwargs.get("timeout") is not None
