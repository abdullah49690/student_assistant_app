
from pathlib import Path

pdf_path = Path("media/books/Operating System CIT-333.pdf")

print("Project directory:", Path.cwd())
print("Full PDF path:", pdf_path.resolve())
print("File exists:", pdf_path.is_file())
