import database.db as dbm


def login(client, email="demo@spendly.com", password="demo123"):
    return client.post("/login", data=dict(email=email, password=password))


def test_login_email_is_case_insensitive(client):
    assert login(client, email="DEMO@Spendly.com").status_code == 302
    assert client.get("/profile").status_code == 200


def test_register_normalizes_email_and_blocks_case_duplicates(client):
    r = client.post("/register", data=dict(
        name="A", email="Demo@Spendly.com", password="x", confirm_password="x"))
    assert r.status_code == 200
    assert b"Email already registered" in r.data


def test_overlong_password_rejected_on_register_and_login(client):
    long_pw = "p" * 129
    r = client.post("/register", data=dict(
        name="A", email="a@x.com", password=long_pw, confirm_password=long_pw))
    assert r.status_code == 200 and b"too long" in r.data
    assert b"Invalid email or password." in login(client, password=long_pw).data


def test_login_discards_previous_session_data(client):
    with client.session_transaction() as s:
        s["leftover"] = "x"
    login(client)
    with client.session_transaction() as s:
        assert "leftover" not in s and s["user_id"] == 1


def test_stale_session_is_cleared_instead_of_500(client, temp_db):
    login(client)
    conn = dbm.get_db()
    conn.execute("DELETE FROM expenses")
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()
    r = client.post("/expenses/add", data=dict(
        amount="5", category="Food", date="2026-11-01", description="x"))
    assert r.status_code == 302 and r.headers["Location"].endswith("/login")
    with client.session_transaction() as s:
        assert "user_id" not in s


def test_session_cookie_is_samesite_lax(client):
    r = login(client)
    cookie = r.headers.get("Set-Cookie", "")
    assert "SameSite=Lax" in cookie and "HttpOnly" in cookie
