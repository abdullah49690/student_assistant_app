from fastapi import FastAPI
import uvicorn
from app.database.connection import db
from app.routes.student import router as student_main_router
from app.routes.book import router as book_router
from app.routes.auth import router as auth_router
from app.routes.institute import router as institute_router
from app.routes.notes import router as notes_router
from app.routes.notes import student_router as notes_student_router
from app.routes.academic import router as academic_router
from app.routes.past_papers import router as paper_router
from app.routes.past_papers import student_router as student_paper_router


app = FastAPI(
    version= "1.0.0",
    title="Student Assistant App",
    description= "This app helps students, teachers, and institutes connect and share educational resources."
)

@app.get("/health/db")
def check_db():
    db.client.admin.command("ping")
    return "Connected Successfully!"

@app.get("/")
def read_root():
    return "Hello Students"

app.include_router(notes_student_router)
app.include_router(student_paper_router)

app.include_router(student_main_router)

app.include_router(book_router)
app.include_router(auth_router)
app.include_router(institute_router)
app.include_router(academic_router)
app.include_router(notes_router)
app.include_router(paper_router)


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)