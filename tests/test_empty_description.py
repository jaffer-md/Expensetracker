import re
import sqlite3

import pytest


NEW_DATE = "2026-11-20"
NEW_AMOUNT = "77.77"


def login(client):
    client.post("/login", data=dict(email="demo@spendly.com", password="demo123"))


def expense_form(**overrides):
    data = dict(amount=NEW_AMOUNT, category="Food", date=NEW_DATE, description="Lunch")
    data.update(overrides)
    return data


def last_expense_id(temp_db, user_id=1):
    conn = sqlite3.connect(str(temp_db))
    try:
        row = conn.execute(
            "SELECT MAX(id) FROM expenses WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()
    return row[0]


def profile_html(client):
    r = client.get("/profile")
    assert r.status_code == 200, "Expected profile page to render"
    return r.get_data(as_text=True)


def transaction_section(html):
    """Return the transaction table markup if present, else the whole page."""
    m = re.search(r"<table.*?</table>", html, re.S | re.I)
    return m.group(0) if m else html


def assert_no_none_text(html):
    section = transaction_section(html)
    assert ">None<" not in section, "Literal '>None<' rendered in transactions table"
    assert not re.search(r">\s*None\s*<", section), \
        "Description cell shows literal 'None'"
    assert not re.search(r"\bNone\b", section), \
        "Word 'None' appears in the transactions table"


# ------------------------- (1) add with no description ------------------- #

class TestAddWithoutDescription:
    def test_add_missing_description_field_profile_shows_no_none(self, client):
        login(client)
        data = expense_form()
        del data["description"]
        r = client.post("/expenses/add", data=data)
        assert r.status_code == 302, "Expected redirect after successful add"
        assert NEW_AMOUNT in profile_html(client), "New expense should be listed"
        assert_no_none_text(profile_html(client))

    @pytest.mark.parametrize("desc", ["", " ", "   ", "\t", " \t "])
    def test_add_blank_description_profile_shows_no_none(self, client, desc):
        login(client)
        r = client.post("/expenses/add", data=expense_form(description=desc))
        assert r.status_code == 302, "Expected redirect after successful add"
        html = profile_html(client)
        assert NEW_AMOUNT in html, "New expense should be listed"
        assert_no_none_text(html)


# ------------------------- (2) edit clearing description ----------------- #

class TestEditClearingDescription:
    @pytest.mark.parametrize("desc", ["", "   ", "\t"])
    def test_edit_clear_description_profile_shows_no_none(self, client, temp_db, desc):
        login(client)
        client.post("/expenses/add", data=expense_form(description="Original text"))
        exp_id = last_expense_id(temp_db)
        assert "Original text" in profile_html(client), "Precondition: description shown"

        r = client.post(
            f"/expenses/{exp_id}/edit", data=expense_form(description=desc)
        )
        assert r.status_code == 302, "Expected redirect after successful edit"

        html = profile_html(client)
        assert NEW_AMOUNT in html, "Edited expense should still be listed"
        assert "Original text" not in html, "Old description should be gone"
        assert_no_none_text(html)

    def test_edit_seeded_expense_clear_description_shows_no_none(self, client):
        login(client)
        r = client.post("/expenses/1/edit", data=expense_form(description=""))
        assert r.status_code == 302, "Expected redirect after successful edit"
        assert_no_none_text(profile_html(client))


# ------------------------- (3) real description still shown -------------- #

class TestRealDescriptionStillDisplayed:
    def test_add_with_description_is_displayed(self, client):
        login(client)
        client.post("/expenses/add", data=expense_form(description="Team lunch"))
        html = profile_html(client)
        assert "Team lunch" in html, "Real description must be displayed"
        assert_no_none_text(html)

    def test_edit_to_real_description_is_displayed(self, client, temp_db):
        login(client)
        client.post("/expenses/add", data=expense_form(description=""))
        exp_id = last_expense_id(temp_db)
        r = client.post(
            f"/expenses/{exp_id}/edit", data=expense_form(description="Dinner out")
        )
        assert r.status_code == 302
        html = profile_html(client)
        assert "Dinner out" in html, "Updated description must be displayed"
        assert_no_none_text(html)
