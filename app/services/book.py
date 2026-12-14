from bson import ObjectId
from app.database.connection import book_collection
import re

def create_book(book_data: dict ):
    metadata_field=[
        "qualification_id",
        "program_id",
        "board",
        "subject",
        "study_level_id",
    ]

    for field in metadata_field:
        if book_data.get(field):
            book_data[field] = book_data[field].strip().lower()


    result = book_collection.insert_one(book_data)

    return str(result.inserted_id)


def read_book(book_id):
    book = book_collection.find_one(
        {"_id": ObjectId(book_id)},
        {"title":1, "pdf_path":1}
    )

    return book

def find_all_books(
        qualification_id=None,
        program_id=None,
        board=None,
        subject=None,
        study_level_id=None,
        search=None,
        page=1,
        limit=10
):
    filters = {}

    metadata_fields=[
        "qualification_id",
        "program_id",
        "board",
        "subject",
        "study_level_id",

    ]

    metadata_values= {
        "qualification_id":qualification_id,
        "program_id":program_id,
        "board":board,
        "subject":subject,
        "study_level_id":study_level_id,

    }

    for field in metadata_fields:
        value = metadata_values[field]

        if value:
            filters[field] = {
                "$regex": f"^{re.escape(value.strip())}$",
                "$options": "i"
            }

    if search:
        filters["$or"] = [
            {"title":{"$regex": search, "$options":"i"}},
            {"author":{"$regex": search, "$options": "i"}}
        ]

    skip = (page -1)*limit

    books = list(book_collection.find(filters)
                .sort("_id", 1).skip(skip).limit(limit))

    total_books= book_collection.count_documents(filters)

    for book in books:
        book["_id"] = str(book["_id"])

    total_pages = (total_books + limit -1) //limit

    # book_count = len(books)

    return {
        "Books":books,
        "Pagination": {
            "Current page": page,
            "Books per page": limit,
            "Total books": total_books,
            "Total pages": total_pages
        }
    }


def get_book_detail(book_id):
    detail = book_collection.find_one({"_id": ObjectId(book_id)})

    if detail:
        detail["_id"] = str(detail["_id"])

    return detail