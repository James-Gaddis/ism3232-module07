# tools.py
# Author: James Gaddis

import database


class CrescendoTools:
    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the available chatbot tools."""
        return [
            self.look_up_appointment,
            self.check_stock,
            self.check_status,
            self.reschedule_appointment,
            self.check_request,
        ]

    def clean(self, arguments, key):
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False

    def look_up_appointment(self, appointment_id):
        """Find the scheduled time of an appointment.

        Args:
            appointment_id: The customer's appointment ID or sentence.
        """
        for appointment in database.all_appointments(self.db_file):
            record_id = appointment["appointment_id"]

            if self.words(record_id) in self.words(appointment_id):
                return (
                    f"Appointment {record_id} is scheduled for "
                    f"{appointment['availability']}."
                )

        return "Appointment not found."

    def check_stock(self, name):
        """Find the price and available stock of a product.

        Args:
            name: The product name or customer sentence.
        """
        names = database.product_names(self.db_file)

        for product_name in sorted(names, key=len, reverse=True):
            if self.words(product_name) in self.words(name):
                product = database.find_product(self.db_file, product_name)

                return (
                    f"{product['name']} costs "
                    f"${product['price']:.2f} and has "
                    f"{product['stock']} available in stock."
                )

        return "Product not found."

    def check_status(self, appointment_id):
        """Check the current repair status of an instrument.

        Args:
            appointment_id: The customer's appointment ID or sentence.
        """
        for appointment in database.all_appointments(self.db_file):
            record_id = appointment["appointment_id"]

            if self.words(record_id) in self.words(appointment_id):
                return (
                    f"Your {appointment['item']} is currently {appointment['status']}."
                )

        return "Appointment not found."

    def reschedule_appointment(self, appointment_id, new_time):
        """Submit a rescheduling request for staff review.

        Args:
            appointment_id: The appointment being rescheduled.
            new_time: The requested new appointment date and time.
        """
        appointment = database.find_appointment(self.db_file, appointment_id)

        if appointment is None:
            return "Appointment not found."

        number = database.add_change_request(self.db_file, appointment_id, new_time)

        return f"Request {number} has been submitted and is under review."

    def check_request(self, number):
        """Check the status of a rescheduling request.

        Args:
            number: The rescheduling request number.
        """
        for word in self.words(str(number)).split():
            if word.isdecimal():
                request = database.find_request(self.db_file, int(word))

                if request is not None:
                    return (
                        f"Request {request['number']} for appointment "
                        f"{request['appointment_id']} is "
                        f"{request['status']}."
                    )

        return "Request not found."

    def run(self, tool_name, arguments, history):
        """Validate and execute an available tool."""

        if tool_name == "look_up_appointment":
            appointment_id = self.clean(arguments, "appointment_id")

            if not appointment_id:
                return "Please provide an appointment ID."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            return self.look_up_appointment(appointment_id)

        if tool_name == "check_stock":
            name = self.clean(arguments, "name")

            if not name:
                return "Please provide a product name."

            if not self.customer_said(history, name):
                return "The customer has not given that product name."

            return self.check_stock(name)

        if tool_name == "check_status":
            appointment_id = self.clean(arguments, "appointment_id")

            if not appointment_id:
                return "Please provide an appointment ID."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            return self.check_status(appointment_id)

        if tool_name == "reschedule_appointment":
            appointment_id = self.clean(arguments, "appointment_id")
            new_time = self.clean(arguments, "new_time")

            if not appointment_id or not new_time:
                return "Please provide an appointment ID and new time."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            if not self.customer_said(history, new_time):
                return "The customer has not given that appointment time."

            return self.reschedule_appointment(appointment_id, new_time)

        if tool_name == "check_request":
            number = self.clean(arguments, "number")

            if not number:
                return "Please provide a request number."

            if not self.customer_said(history, number):
                return "The customer has not given that request number."

            return self.check_request(number)

        return "Unknown tool."
