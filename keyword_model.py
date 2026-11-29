# keyword_model.py
# Author: James Gaddis


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if "request" in text:
            return {"tool": "check_request", "arguments": {"number": last["content"]}}

        if "stock" in text or "price" in text or "cost" in text:
            return {"tool": "check_stock", "arguments": {"name": last["content"]}}

        if "status" in text or "repair" in text:
            return {
                "tool": "check_status",
                "arguments": {"appointment_id": last["content"]},
            }

        if "reschedule" in text or "change my appointment" in text:
            return {
                "text": "Please provide your appointment ID and requested new time."
            }

        if "appointment" in text:
            return {
                "tool": "look_up_appointment",
                "arguments": {"appointment_id": last["content"]},
            }

        if "hours" in text or "close" in text or "open" in text:
            return {"text": "Our store hours are 9 AM to 7 PM every day."}

        if "hello" in text:
            return {"text": "Hello! I'm Viola. How can I help you today?"}

        return {
            "text": "I'm not sure how to help with that. "
            "I can check appointments, repair statuses, "
            "product stock, or rescheduling requests."
        }
