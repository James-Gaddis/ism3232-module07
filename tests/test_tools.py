# test_tools.py
# Author: James Gaddis

import database
from tools import CrescendoTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return CrescendoTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_appointment",
        {"appointment_id": "When is appointment A100?"},
        customer("When is appointment A100?"),
    )

    assert "3:00 PM" in reply


def test_check_stock_finds_product_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "check_stock",
        {"name": "Do you have violin strings?"},
        customer("Do you have violin strings?"),
    )

    assert "Violin Strings" in reply
    assert "$50.00" in reply
    assert "20" in reply


def test_check_repair_status(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "check_status",
        {"appointment_id": "A100"},
        customer("What is the status of A100?"),
    )

    assert "in progress" in reply


def test_change_request_waits(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "reschedule_appointment",
        {"appointment_id": "A100", "new_time": "4:00 PM"},
        customer("Change appointment A100 to 4:00 PM"),
    )

    assert "under review" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1

    appointment = database.find_appointment(tools.db_file, "A100")

    assert appointment["availability"] == "3:00 PM"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(" unknown_tool", {}, customer("Hello"))

    assert "Unknown tool" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run("look_up_appointment", {}, customer("When is my appointment?"))

    assert "Please provide an appointment ID" in reply


def test_made_up_appointment_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_appointment", {"appointment_id": "A101"}, customer("When is A100?")
    )

    assert "has not given that appointment ID" in reply


def test_made_up_appointment_time_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "reschedule_appointment",
        {"appointment_id": "A100", "new_time": "5:00 PM"},
        customer("Change A100 to 4:00 PM"),
    )

    assert "has not given that appointment time" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_check_request_status(tmp_path):
    tools = make_tools(tmp_path)

    database.add_change_request(tools.db_file, "A100", "4:00 PM")

    reply = tools.run(
        "check_request", {"number": "1"}, customer("What is the status of request 1?")
    )

    assert "under review" in reply
