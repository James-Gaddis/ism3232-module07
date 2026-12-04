# test_database.py
# Author: James Gaddis

import database


def make_db(tmp_path):
    db_file = tmp_path / "crescendo.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)

    database.create_tables(db_file)

    assert len(database.all_appointments(db_file)) == 6
    assert len(database.product_names(db_file)) == 8


def test_find_appointment_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_appointment(db_file, "A100") is not None
    assert database.find_appointment(db_file, "A10") is None
    assert database.find_appointment(db_file, "A999") is None


def test_sql_in_an_appointment_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_appointment(db_file, "SELECT A100") is None
    assert database.find_appointment(db_file, "A100'") is None
    assert len(database.all_appointments(db_file)) == 6


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    first = database.add_change_request(db_file, "A100", "4:00 PM")
    second = database.add_change_request(db_file, "A101", "2:00 PM")

    assert first == 1
    assert second == 2

    requests = database.waiting_requests(db_file)

    assert len(requests) == 2
    assert requests[0]["status"] == "under review"
    assert requests[1]["status"] == "under review"
    assert database.find_appointment(db_file, "A100")["availability"] == "3:00 PM"


def test_approve_changes_the_time_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "A100", "4:00 PM")

    assert database.approve_request(db_file, 1) is True
    assert database.find_appointment(db_file, "A100")["availability"] == "4:00 PM"
    assert database.approve_request(db_file, 1) is False
    assert database.find_request(db_file, 1)["status"] == "approved"
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "A100", "5:00 PM")

    assert database.reject_request(db_file, 1) is True
    assert database.find_appointment(db_file, "A100")["availability"] == "3:00 PM"
    assert database.approve_request(db_file, 1) is False
    assert database.find_request(db_file, 1)["status"] == "rejected"
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_appointments(tmp_path):
    db_file = make_db(tmp_path)
    report = database.appointments_by_status(db_file)

    assert report == [
        {"status": "Ready for pickup", "appointments": 2},
        {"status": "in progress", "appointments": 2},
        {"status": "in queue", "appointments": 2},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)

    database.restock(db_file, "Violin", 25)

    assert database.find_product(db_file, "Violin")["stock"] == 25


def test_restock_leaves_other_products_unchanged(tmp_path):
    db_file = make_db(tmp_path)

    database.restock(db_file, "Violin", 25)

    assert database.find_product(db_file, "Violin")["stock"] == 25
    assert database.find_product(db_file, "Viola")["stock"] == 4
