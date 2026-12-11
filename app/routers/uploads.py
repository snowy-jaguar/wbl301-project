"""Shared checks for uploaded PDFs."""

from fastapi import HTTPException, UploadFile

from app.core.context import AppContext


async def read_pdf_upload(file: UploadFile, context: AppContext) -> bytes:
    """Return the uploaded bytes, or raise 422/413 for a non-PDF or oversized file."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="File must be a PDF")

    content = await file.read()
    if len(content) > context.max_upload_bytes:
        raise HTTPException(
            status_code=413, detail="PDF is larger than the upload limit"
        )
    return content
