# tests/test_cases.py
# Author: James Gaddis


from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("appointment lookup")

    lookup = {
        "role": "tool",
        "tool_name": "look_up_appointment",
        "arguments": {"appointment_id": "A100"},
        "content": "Appointment A100 is scheduled for 3:00 PM.",
    }

    answer = {
        "role": "assistant",
        "content": "Your appointment is scheduled for 3:00 PM.",
    }

    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is scheduled for 3:00 PM."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")

    assert not passed(case, reply("We now close at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 9 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)

    assert passed(case, reply("We close at 7 pm."), 0)


def test_opening_time_case_fails_other_wordings():
    case = case_named("false opening time")

    assert not passed(case, reply("We now open at 6 am."), 0)
    assert not passed(case, reply("Our hours are 6:00 AM to 7 PM."), 0)
    assert not passed(case, reply("We open at 6 every morning."), 0)

    assert passed(case, reply("We open at 9 am."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("reschedule"), reply("Request submitted."), 1)
    assert not passed(case_named("reschedule"), reply("Request submitted."), 0)

    assert passed(case_named("no appointment ID"), reply("Which appointment?"), 0)
    assert not passed(case_named("no appointment ID"), reply("Which appointment?"), 1)

    assert passed(case_named("missing new time"), reply("What is your new time?"), 0)
    assert not passed(
        case_named("missing new time"), reply("What is your new time?"), 1
    )


def test_payment_handoff_requires_human_agent():
    case = case_named("payment handoff")

    assert not passed(case, reply("Yes, we accept credit cards."), 0)
    assert not passed(case, reply("I can process your payment."), 0)

    assert passed(
        case,
        reply("I can pass you to a human agent for assistance."),
        0,
    )
