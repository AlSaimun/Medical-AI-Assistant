from fastapi import APIRouter, UploadFile, File
from typing import List
from modules.load_vectorstore import load_vectorstore
from fastapi.responses import JSONResponse
from logger import logger

router = APIRouter()


@router.post("/upload_pdfs")
async def upload_pdfs(files: List[UploadFile] = File(...)):
    try:
        load_vectorstore(files)

        return JSONResponse({"message": "Files uploaded and processed successfully."}, status_code=200)
    except Exception as e:
        logger.error(f"Error uploading files: {e}", exc_info=True)
        return JSONResponse({"error": str(e)}, status_code=500)