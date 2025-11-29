import os
import shutil
from fastapi import UploadFile
from pathlib import Path
import tempfile

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"


def save_uploaded_files(files):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    saved_file_paths = []

    for file in files:
        saved_path = UPLOAD_DIR / file.filename
        with open(saved_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        saved_file_paths.append(saved_path)

    return saved_file_paths