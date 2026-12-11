"""Upload a PDF and see its layout, with all client text redacted."""

from fastapi import APIRouter, File, UploadFile

router = APIRouter(prefix="/inspection", tags=["inspection"])


@router.post("")
async def inspect_pdf(file: UploadFile = File(...)) -> dict:
    """Return the redacted structure of an uploaded PDF."""
    raise NotImplementedError
