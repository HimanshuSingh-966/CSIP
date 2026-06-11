from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import Dict, Any
from app.services.pdf_extractor import PDFExtractorService

router = APIRouter()

def get_pdf_extractor() -> PDFExtractorService:
    return PDFExtractorService()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@router.post("/extract-pdf")
async def extract_pdf(
    file: UploadFile = File(...),
    extractor: PDFExtractorService = Depends(get_pdf_extractor)
) -> Dict[str, Any]:
    """
    Extract soil parameters and metadata from an uploaded PDF Soil Health Card or lab report.
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Uploaded file must be a PDF")
        
    # Read file content to check size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"File too large. Maximum size is {MAX_FILE_SIZE / 1024 / 1024} MB")
        
    # Reset file cursor for the extractor
    await file.seek(0)
    
    try:
        result = await extractor.extract_from_file(file)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
