
from pathlib import Path

project = Path("slot-booking-service")

# Folders
folders = [
    "app",
    "tests"
]

# Empty files
files = [
    "DESIGN.md",
    "README.md",
    "requirements.txt",
    "pytest.ini",
    ".gitignore",

    "app/__init__.py",
    "app/main.py",
    "app/service.py",
    "app/slots.py",
    "app/repository.py",
    "app/locale_in.py",
    "app/config.py",
    "app/errors.py",

    "tests/conftest.py",
    "tests/test_booking.py",
    "tests/test_locale_and_api.py"
]

# Create project directory
project.mkdir(exist_ok=True)

# Create folders
for folder in folders:
    (project / folder).mkdir(parents=True, exist_ok=True)

# Create empty files
for file in files:
    file_path = project / file
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.touch(exist_ok=True)

print("Project structure created successfully!")
print(project.resolve())
