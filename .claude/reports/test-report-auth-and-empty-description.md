# Test Report — new test files

Generated: 2026-11-29 22:02

## tests/test_auth.py
```
============================= test session starts ==============================
platform darwin -- Python 3.9.6, pytest-8.3.5, pluggy-1.6.0 -- /Users/jaffermohammed/Desktop/Expense_Tracker_Basic/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/jaffermohammed/Desktop/Expense_Tracker_Basic
plugins: flask-1.3.0
collecting ... collected 39 items

tests/test_auth.py::test_get_register_returns_200_with_form PASSED       [  2%]
tests/test_auth.py::test_get_login_returns_200_with_form PASSED          [  5%]
tests/test_auth.py::test_login_page_links_to_register PASSED             [  7%]
tests/test_auth.py::TestRegister::test_valid_registration_redirects_to_login PASSED [ 10%]
tests/test_auth.py::TestRegister::test_valid_registration_creates_user PASSED [ 12%]
tests/test_auth.py::TestRegister::test_new_user_can_log_in_after_registering PASSED [ 15%]
tests/test_auth.py::TestRegister::test_password_not_stored_in_plaintext PASSED [ 17%]
tests/test_auth.py::TestRegister::test_seeded_demo_password_not_plaintext PASSED [ 20%]
tests/test_auth.py::TestRegister::test_missing_field_rerenders_with_error_and_no_account[name] PASSED [ 23%]
tests/test_auth.py::TestRegister::test_missing_field_rerenders_with_error_and_no_account[email] PASSED [ 25%]
tests/test_auth.py::TestRegister::test_missing_field_rerenders_with_error_and_no_account[password] PASSED [ 28%]
tests/test_auth.py::TestRegister::test_missing_field_rerenders_with_error_and_no_account[confirm_password] PASSED [ 30%]
tests/test_auth.py::TestRegister::test_omitted_field_rerenders_with_no_account PASSED [ 33%]
tests/test_auth.py::TestRegister::test_mismatched_passwords_rerenders_with_error PASSED [ 35%]
tests/test_auth.py::TestRegister::test_existing_email_rerenders_with_error PASSED [ 38%]
tests/test_auth.py::TestRegister::test_duplicate_registration_creates_only_one_user PASSED [ 41%]
tests/test_auth.py::TestRegister::test_sql_injection_in_email_is_stored_literally_or_rejected PASSED [ 43%]
tests/test_auth.py::TestLogin::test_valid_login_redirects PASSED         [ 46%]
tests/test_auth.py::TestLogin::test_valid_login_sets_session_user_id PASSED [ 48%]
tests/test_auth.py::TestLogin::test_valid_login_grants_profile_access PASSED [ 51%]
tests/test_auth.py::TestLogin::test_profile_requires_login_for_guest PASSED [ 53%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[demo@spendly.com-wrongpass] PASSED [ 56%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[nobody@example.com-demo123] PASSED [ 58%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[nobody@example.com-whatever] PASSED [ 61%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[-] PASSED [ 64%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[-demo123] PASSED [ 66%]
tests/test_auth.py::TestLogin::test_invalid_login_shows_generic_error[demo@spendly.com-] PASSED [ 69%]
tests/test_auth.py::TestLogin::test_invalid_login_does_not_grant_access[demo@spendly.com-wrongpass] PASSED [ 71%]
tests/test_auth.py::TestLogin::test_invalid_login_does_not_grant_access[nobody@example.com-demo123] PASSED [ 74%]
tests/test_auth.py::TestLogin::test_invalid_login_does_not_grant_access[-] PASSED [ 76%]
tests/test_auth.py::TestLogin::test_invalid_login_error_is_same_for_wrong_password_and_unknown_email PASSED [ 79%]
tests/test_auth.py::TestLogin::test_sql_injection_in_login_email_fails PASSED [ 82%]
tests/test_auth.py::TestLogout::test_logout_redirects PASSED             [ 84%]
tests/test_auth.py::TestLogout::test_logout_clears_session PASSED        [ 87%]
tests/test_auth.py::TestLogout::test_profile_redirects_to_login_after_logout PASSED [ 89%]
tests/test_auth.py::TestLogout::test_navbar_shows_sign_in_after_logout PASSED [ 92%]
tests/test_auth.py::TestLogout::test_logout_without_login_does_not_error PASSED [ 94%]
tests/test_auth.py::TestLogout::test_logout_does_not_return_raw_stub_string PASSED [ 97%]
tests/test_auth.py::TestLogout::test_guest_navbar_shows_sign_in PASSED   [100%]

============================= 39 passed in 19.76s ==============================
```

## tests/test_empty_description.py

Expected: 10 failures until templates/profile.html:81 renders a placeholder for a None description.

```
tests/test_empty_description.py::TestAddWithoutDescription::test_add_missing_description_field_profile_shows_no_none FAILED [  8%]
tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[] FAILED [ 16%]
tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[ ] FAILED [ 25%]
tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[   ] FAILED [ 33%]
tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[\t] FAILED [ 41%]
tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[ \t ] FAILED [ 50%]
tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[] FAILED [ 58%]
tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[   ] FAILED [ 66%]
tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[\t] FAILED [ 75%]
tests/test_empty_description.py::TestEditClearingDescription::test_edit_seeded_expense_clear_description_shows_no_none FAILED [ 83%]
tests/test_empty_description.py::TestRealDescriptionStillDisplayed::test_add_with_description_is_displayed PASSED [ 91%]
tests/test_empty_description.py::TestRealDescriptionStillDisplayed::test_edit_to_real_description_is_displayed PASSED [100%]
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_missing_description_field_profile_shows_no_none
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[]
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[ ]
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[   ]
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[\t]
FAILED tests/test_empty_description.py::TestAddWithoutDescription::test_add_blank_description_profile_shows_no_none[ \t ]
FAILED tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[]
FAILED tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[   ]
FAILED tests/test_empty_description.py::TestEditClearingDescription::test_edit_clear_description_profile_shows_no_none[\t]
FAILED tests/test_empty_description.py::TestEditClearingDescription::test_edit_seeded_expense_clear_description_shows_no_none
========================= 10 failed, 2 passed in 8.21s =========================
```
