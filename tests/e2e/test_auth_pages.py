"""
Playwright E2E tests for registration and login pages.

Positive:
  - Register with valid email/password → success message + JWT in localStorage
  - Login with correct credentials → success message + JWT stored

Negative:
  - Register with short password → front-end error (no API call needed)
  - Login with wrong password → 401 → invalid credentials message
"""

import os
import uuid

import pytest

BASE_URL = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000")


def _unique_email(prefix: str = "user") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}@example.com"


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "base_url": BASE_URL,
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.mark.e2e
def test_register_valid_data_shows_success(page):
    email = _unique_email("reg_ok")
    password = "ValidPass123"

    page.goto("/register")
    page.fill("#email", email)
    page.fill("#password", password)
    page.fill("#confirm-password", password)
    page.click("#register-submit")

    message = page.locator("#message")
    message.wait_for(state="visible")
    assert "success" in (message.get_attribute("class") or "")
    assert "successful" in message.inner_text().lower()

    token = page.evaluate("() => localStorage.getItem('jwt_token')")
    assert token, "Expected JWT to be stored in localStorage after registration"


@pytest.mark.e2e
def test_login_valid_credentials_stores_token(page):
    email = _unique_email("login_ok")
    password = "ValidPass123"

    reg = page.request.post(
        f"{BASE_URL}/register",
        data={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    assert reg.status == 201

    page.goto("/login")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("#login-submit")

    message = page.locator("#message")
    message.wait_for(state="visible")
    assert "success" in (message.get_attribute("class") or "")
    text = message.inner_text().lower()
    assert "successful" in text or "jwt" in text

    token = page.evaluate("() => localStorage.getItem('jwt_token')")
    assert token, "Expected JWT to be stored in localStorage after login"


@pytest.mark.e2e
def test_register_short_password_shows_frontend_error(page):
    page.goto("/register")
    page.fill("#email", _unique_email("short_pw"))
    page.fill("#password", "abc")
    page.fill("#confirm-password", "abc")
    page.click("#register-submit")

    message = page.locator("#message")
    message.wait_for(state="visible")
    assert "error" in (message.get_attribute("class") or "")
    text = message.inner_text().lower()
    assert "8" in text or "password" in text
    token = page.evaluate("() => localStorage.getItem('jwt_token')")
    assert not token


@pytest.mark.e2e
def test_login_wrong_password_shows_invalid_credentials(page):
    email = _unique_email("bad_login")
    password = "CorrectPass1"

    reg = page.request.post(
        f"{BASE_URL}/register",
        data={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    assert reg.status == 201

    page.goto("/login")
    page.fill("#email", email)
    page.fill("#password", "WrongPass99")
    page.click("#login-submit")

    message = page.locator("#message")
    message.wait_for(state="visible")
    assert "error" in (message.get_attribute("class") or "")
    assert "invalid credentials" in message.inner_text().lower()
