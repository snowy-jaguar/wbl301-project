"""Upload a CE answer PDF and preview the extracted answers."""

import logging

import pymupdf
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.context import AppContext, get_context
from app.services import extraction

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/extraction", tags=["extraction"])


@router.post("")
async def extract_pdf(
    file: UploadFile = File(...),
    context: AppContext = Depends(get_context),
) -> dict:
    """Return the raw answers and the structured fields from an uploaded PDF."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="File must be a PDF")

    content = await file.read()
    if len(content) > context.max_upload_bytes:
        raise HTTPException(
            status_code=413, detail="PDF is larger than the upload limit"
        )

    try:
        answers, report_date = extraction.extract_answers(content)
    except pymupdf.FileDataError as exc:
        raise HTTPException(
            status_code=422, detail=f"Could not read PDF: {exc}"
        ) from exc

    if not answers:
        raise HTTPException(
            status_code=422,
            detail="No CE question answers found. Is this an IASME/Pervade answer report?",
        )

    logger.info("Extracted %d answers from %s", len(answers), file.filename)
    return {
        "answers": answers,
        "extracted": extraction.build_extraction(answers, report_date),
    }
