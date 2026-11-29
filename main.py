# main.py
# Author: James Gaddis

from agent import SupportChatbot
from database import (
    all_appointments,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import CrescendoTools

create_tables(DB_FILE)

bot = SupportChatbot(
    "Viola", INSTRUCTIONS, CrescendoTools(DB_FILE), OllamaModel(MODEL_NAME)
)

print("Welcome to The Crescendo!")
print("Type a message, or type quit to stop.")

user_message = input("You: ")

while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")

for request in waiting_requests(DB_FILE):
    number = request["number"]

    print(
        f"Request {number}: Appointment "
        f"{request['appointment_id']} to {request['new_time']}"
    )

    answer = input("Approve? yes or no: ")

    if answer == "yes":
        if approve_request(DB_FILE, number):
            print(f"Request {number} approved.")
        else:
            print(f"Request {number} could not be approved.")

    elif answer == "no":
        if reject_request(DB_FILE, number):
            print(f"Request {number} rejected.")
        else:
            print(f"Request {number} could not be rejected.")

    else:
        print(f"Request {number} is still waiting.")

print("Current appointments:")

for appointment in all_appointments(DB_FILE):
    print(
        appointment["appointment_id"],
        appointment["customer"],
        appointment["item"],
        appointment["status"],
        appointment["availability"],
    )
