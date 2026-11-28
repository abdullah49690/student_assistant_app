from bson import ObjectId
from app.database.connection import student_collection
from fastapi import HTTPException

def create_student(student_data:dict):
    result = student_collection.insert_one(student_data)

    return str(result.inserted_id)



def fetch_std_byid(student_id:str):
    object_id = ObjectId(student_id)

    result = student_collection.find_one({"_id":object_id})

    if result is None:
        return None

    result["id"] = str(result.pop("_id"))

    return result


def student_update(student_id: str, into_dict: dict):

    object_id = ObjectId(student_id)
    search = student_collection.update_one({"_id":object_id},{"$set":into_dict})

    return search

def student_delete(student_id:str):
    object_id = ObjectId(student_id)

    search_in_db = student_collection.delete_one({"_id":object_id})
    return search_in_db