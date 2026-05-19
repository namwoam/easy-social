# Add CAPTCHA to registration flow

## Background

After Easy Social went live, product manager Debbie reported that the registration flow lacks a graphical CAPTCHA. Automated bot accounts are flooding the platform and creating spam content.

## Problem

Anyone can submit the registration form without proving they are human. This makes it easy for bots to mass-create accounts and post spam.

## Acceptance Criteria

- [ ] The registration page displays a graphical verification code image.
- [ ] Users must enter the verification code before an account is created.
- [ ] Incorrect, missing, or expired verification codes block registration and show a clear error message.
- [ ] Users can refresh the verification code without reloading the entire page.
- [ ] Valid verification codes allow successful registration.
- [ ] Unit tests cover captcha generation and validation logic.
- [ ] Integration tests cover registration success and failure paths.
- [ ] End-to-end (Selenium) tests cover registration with valid and invalid captcha input.
