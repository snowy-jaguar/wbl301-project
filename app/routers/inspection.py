"""Upload a PDF and see its layout, with all client text redacted."""

import logging

import pymupdf
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.context import AppContext, get_context
from app.routers.uploads import read_pdf_upload
from app.services import inspection

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/inspection", tags=["inspection"])


@router.post("")
async def inspect_pdf(
    file: UploadFile = File(...),
    context: AppContext = Depends(get_context),
) -> dict:
    """Return the redacted structure of an uploaded PDF.

    Answers are never returned here; use scripts/inspect_pdfs.py locally
    for full text.
    """
    content = await read_pdf_upload(file, context)
    try:
        report = inspection.inspect_pdf(content)
    except pymupdf.FileDataError as exc:
        raise HTTPException(
            status_code=422, detail=f"Could not read PDF: {exc}"
        ) from exc

    logger.info(
        "Inspected PDF %s (%d pages)", report["fingerprint"], report["page_count"]
    )
    return report
