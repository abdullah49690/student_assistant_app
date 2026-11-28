# Student Assistant

Student Assistant is an educational platform designed to help students access learning resources and connect with teachers and educational institutes.

## Tech Stack

- **Backend:** Python, FastAPI
- **Database:** MongoDB
- **Authentication:** JWT
- **Password Hashing:** Argon2
- **PDF Management:** Local file storage

## Current Features

- User registration with role-based accounts
- Student, Teacher, and Institute roles
- JWT-based authentication
- Public educational Books section
- PDF reading and resource management
- Book search, filtering, and pagination

## Project Structure

```text
student_app_project/
├── app/
│   ├── database/
│   ├── models/
│   ├── routes/
│   ├── schema/
│   ├── services/
│   └── main.py
├── media/
│   └── books/
├── requirements.txt
└── README.md
```

## Setup and Installation

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root and configure the required environment variables, including `SECRET_KEY`.
5. Make sure MongoDB is running locally.

## Run the Application

```bash
uvicorn app.main:app --reload
```

Open the API documentation at:

`http://127.0.0.1:8000/docs`

## Project Status

Currently under active development as a Final Year Project (FYP).