from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")

client.admin.command("ping")
print("Connection Successful!")

db = client["student_assistant_db"]

student_collection = db["students"]
book_collection = db["books"]
user_collection = db["users"]
user_collection.create_index("email", unique=True)
notes_collection = db["notes"]
papers_collection = db["past_papers"]
