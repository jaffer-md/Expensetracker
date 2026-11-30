import sqlite3

import pytest

DEMO_EMAIL = "demo@spendly.com"
DEMO_PASSWORD = "demo123"
INVALID_MSG = b"Invalid email or password."


def login(client, email=DEMO_EMAIL, password=DEMO_PASSWORD):
    return client.post("/login", data=dict(email=email, password=password))


def register_form(**overrides):
    data = dict(
        name="New User",
        email="newuser@example.com",
        password="secret123",
        confirm_password="secret123",
    )
    data.update(overrides)
    return data


def user_rows(temp_db):
    conn = sqlite3.connect(str(temp_db))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return rows


def user_by_email(temp_db, email):
    conn = sqlite3.connect(str(temp_db))
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row


def assert_redirects_to_login(response):
    assert response.status_code == 302, "Expected redirect"
    assert response.headers["Location"].endswith("/login"), "Expected redirect to /login"


# ------------------------------ GET pages ------------------------------ #

def test_get_register_returns_200_with_form(client):
    r = client.get("/register")
    assert r.status_code == 200
    for field in (b'name="name"', b'name="email"', b'name="password"',
                  b'name="confirm_password"'):
        assert field in r.data, f"Expected input {field!r} on register form"


def test_get_login_returns_200_with_form(client):
    r = client.get("/login")
    assert r.status_code == 200
    assert b'name="email"' in r.data
    assert b'name="password"' in r.data


def test_login_page_links_to_register(client):
    r = client.get("/login")
    assert b"/register" in r.data, "Expected link to register page"


# ----------------------------- registration ---------------------------- #

class TestRegister:
    def test_valid_registration_redirects_to_login(self, client, temp_db):
        r = client.post("/register", data=register_form())
        assert_redirects_to_login(r)

    def test_valid_registration_creates_user(self, client, temp_db):
        before = len(user_rows(temp_db))
        client.post("/register", data=register_form())
        rows = user_rows(temp_db)
        assert len(rows) == before + 1
        row = user_by_email(temp_db, "newuser@example.com")
        assert row is not None, "Expected new user row"
        assert row["name"] == "New User"

    def test_new_user_can_log_in_after_registering(self, client, temp_db):
        client.post("/register", data=register_form())
        r = login(client, "newuser@example.com", "secret123")
        assert r.status_code == 302
        assert client.get("/profile").status_code == 200

    def test_password_not_stored_in_plaintext(self, client, temp_db):
        client.post("/register", data=register_form())
        row = user_by_email(temp_db, "newuser@example.com")
        assert row["password_hash"] != "secret123", "Password stored in plaintext"
        assert "secret123" not in row["password_hash"]
        assert row["password_hash"], "Expected non-empty hash"

    def test_seeded_demo_password_not_plaintext(self, temp_db):
        row = user_by_email(temp_db, DEMO_EMAIL)
        assert row["password_hash"] != DEMO_PASSWORD

    @pytest.mark.parametrize("missing", ["name", "email", "password", "confirm_password"])
    def test_missing_field_rerenders_with_error_and_no_account(
            self, client, temp_db, missing):
        before = len(user_rows(temp_db))
        r = client.post("/register", data=register_form(**{missing: ""}))
        assert r.status_code == 200, "Expected form re-render, not redirect"
        assert b'name="confirm_password"' in r.data, "Expected register form"
        assert len(user_rows(temp_db)) == before, "No account should be created"
        assert user_by_email(temp_db, "newuser@example.com") is None

    def test_omitted_field_rerenders_with_no_account(self, client, temp_db):
        before = len(user_rows(temp_db))
        data = register_form()
        del data["name"]
        r = client.post("/register", data=data)
        assert r.status_code == 200
        assert len(user_rows(temp_db)) == before

    def test_mismatched_passwords_rerenders_with_error(self, client, temp_db):
        before = len(user_rows(temp_db))
        r = client.post("/register", data=register_form(confirm_password="different"))
        assert r.status_code == 200
        assert b"Passwords do not match" in r.data
        assert len(user_rows(temp_db)) == before
        assert user_by_email(temp_db, "newuser@example.com") is None

    def test_existing_email_rerenders_with_error(self, client, temp_db):
        before = len(user_rows(temp_db))
        r = client.post("/register", data=register_form(email=DEMO_EMAIL))
        assert r.status_code == 200
        assert b"Email already registered" in r.data
        assert len(user_rows(temp_db)) == before

    def test_duplicate_registration_creates_only_one_user(self, client, temp_db):
        client.post("/register", data=register_form())
        r = client.post("/register", data=register_form())
        assert r.status_code == 200
        matching = [u for u in user_rows(temp_db) if u["email"] == "newuser@example.com"]
        assert len(matching) == 1

    def test_sql_injection_in_email_is_stored_literally_or_rejected(
            self, client, temp_db):
        before = len(user_rows(temp_db))
        evil = "x'); DROP TABLE users;--@example.com"
        client.post("/register", data=register_form(email=evil))
        rows = user_rows(temp_db)  # table must still exist
        assert len(rows) >= before


# -------------------------------- login -------------------------------- #

class TestLogin:
    def test_valid_login_redirects(self, client):
        r = login(client)
        assert r.status_code == 302
        assert r.headers["Location"] != "", "Expected redirect target"

    def test_valid_login_sets_session_user_id(self, client):
        login(client)
        with client.session_transaction() as sess:
            assert sess.get("user_id") == 1, "Expected session user_id for demo user"

    def test_valid_login_grants_profile_access(self, client):
        login(client)
        assert client.get("/profile").status_code == 200

    def test_profile_requires_login_for_guest(self, client):
        assert_redirects_to_login(client.get("/profile"))

    @pytest.mark.parametrize("email,password", [
        (DEMO_EMAIL, "wrongpass"),
        ("nobody@example.com", DEMO_PASSWORD),
        ("nobody@example.com", "whatever"),
        ("", ""),
        ("", DEMO_PASSWORD),
        (DEMO_EMAIL, ""),
    ])
    def test_invalid_login_shows_generic_error(self, client, email, password):
        r = login(client, email, password)
        assert r.status_code == 200
        assert INVALID_MSG in r.data, "Expected generic error message"

    @pytest.mark.parametrize("email,password", [
        (DEMO_EMAIL, "wrongpass"),
        ("nobody@example.com", DEMO_PASSWORD),
        ("", ""),
    ])
    def test_invalid_login_does_not_grant_access(self, client, email, password):
        login(client, email, password)
        with client.session_transaction() as sess:
            assert "user_id" not in sess
        assert_redirects_to_login(client.get("/profile"))

    def test_invalid_login_error_is_same_for_wrong_password_and_unknown_email(
            self, client):
        a = login(client, DEMO_EMAIL, "wrongpass")
        b = login(client, "nobody@example.com", "wrongpass")
        assert INVALID_MSG in a.data and INVALID_MSG in b.data

    def test_sql_injection_in_login_email_fails(self, client):
        r = login(client, "' OR '1'='1", "' OR '1'='1")
        assert r.status_code == 200
        assert INVALID_MSG in r.data
        assert_redirects_to_login(client.get("/profile"))


# -------------------------------- logout ------------------------------- #

class TestLogout:
    def test_logout_redirects(self, client):
        login(client)
        r = client.get("/logout")
        assert r.status_code == 302

    def test_logout_clears_session(self, client):
        login(client)
        client.get("/logout")
        with client.session_transaction() as sess:
            assert "user_id" not in sess, "Session should be cleared"

    def test_profile_redirects_to_login_after_logout(self, client):
        login(client)
        assert client.get("/profile").status_code == 200
        client.get("/logout")
        assert_redirects_to_login(client.get("/profile"))

    def test_navbar_shows_sign_in_after_logout(self, client):
        login(client)
        r = client.get("/logout", follow_redirects=True)
        assert r.status_code == 200
        assert b"Sign in" in r.data, "Expected Sign in link in navbar after logout"

    def test_logout_without_login_does_not_error(self, client):
        r = client.get("/logout")
        assert r.status_code == 302

    def test_logout_does_not_return_raw_stub_string(self, client):
        r = client.get("/logout", follow_redirects=True)
        assert r.status_code == 200
        assert b"Sign in" in r.data

    def test_guest_navbar_shows_sign_in(self, client):
        r = client.get("/login")
        assert b"Sign in" in r.data
