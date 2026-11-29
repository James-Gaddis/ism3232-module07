# test_agent.py
# Author: James Gaddis

import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import CrescendoTools


class SilentModel:
    """A model that stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)

    return SupportChatbot("Viola", "Be friendly.", CrescendoTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "look_up_appointment",
                {"appointment_id": "A100"},
            ),
            {"text": "Your appointment A100 is scheduled for 3:00 PM."},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("When is my appointment A100?")

    assert bot.history[1]["content"] == ("Appointment A100 is scheduled for 3:00 PM.")


def test_made_up_time_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "reschedule_appointment",
                {
                    "appointment_id": "A102",
                    "new_time": "4:00 PM",
                },
            ),
            {"text": "What is your requested new appointment time?"},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("Please reschedule appointment A102")

    assert database.waiting_requests(bot.tools.db_file) == []


def test_model_chosen_repair_status(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "check_status",
                {"appointment_id": "A100"},
            ),
            {"text": "Your cello is currently in progress."},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("What is the repair status of appointment A100?")

    assert bot.history[1]["content"] == ("Your cello is currently in progress.")


def test_model_chosen_rescheduling_request(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "reschedule_appointment",
                {
                    "appointment_id": "A100",
                    "new_time": "4:00 PM",
                },
            ),
            {"text": "Your request is under review."},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("Please reschedule appointment A100 to 4:00 PM")

    requests = database.waiting_requests(bot.tools.db_file)

    assert len(requests) == 1
    assert requests[0]["appointment_id"] == "A100"
    assert requests[0]["new_time"] == "4:00 PM"
    assert requests[0]["status"] == "under review"

    appointment = database.find_appointment(bot.tools.db_file, "A100")

    assert appointment["availability"] == "3:00 PM"


def test_fallback_model_answers_when_ollama_is_unavailable(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())

    bot = make_bot(tmp_path, model)

    reply = bot.respond("When is appointment A100?")

    assert "3:00 PM" in reply
