import io
import re
import logging
from typing import Dict, Any, List, Tuple
from fastapi import UploadFile

logger = logging.getLogger(__name__)

# Try to import PDF dependencies, fail gracefully if not installed yet
try:
    import pdfplumber
except ImportError:
    pdfplumber = None
    logger.warning("pdfplumber not installed. Text PDF extraction will fail.")

try:
    from pdf2image import convert_from_bytes
    import pytesseract
except ImportError:
    convert_from_bytes = None
    pytesseract = None
    logger.warning("pdf2image or pytesseract not installed. Scanned PDF extraction will fail.")

try:
    import spacy
except ImportError:
    spacy = None
    logger.warning("spacy not installed. NER for missing fields will be disabled.")


class PDFExtractorService:
    """Service to extract soil parameters and metadata from PDF reports."""
    
    # Expected soil parameters
    SOIL_PARAMETERS = [
        "pH", "EC", "OC", "N", "P", "K", "S", "Zn", "Fe", "Mn", "Cu", "B"
    ]
    
    # Mapping of common parameter names to standard keys
    PARAM_MAPPING = {
        "ph": "pH",
        "ec": "EC",
        "electrical conductivity": "EC",
        "oc": "OC",
        "organic carbon": "OC",
        "nitrogen": "N",
        "phosphorus": "P",
        "potassium": "K",
        "sulphur": "S",
        "sulfur": "S",
        "zinc": "Zn",
        "iron": "Fe",
        "manganese": "Mn",
        "copper": "Cu",
        "boron": "B"
    }

    def __init__(self):
        # We might want to load a spacy model here if it becomes necessary
        # self.nlp = spacy.load("en_core_web_sm") if spacy else None
        pass

    async def extract_from_file(self, file: UploadFile) -> Dict[str, Any]:
        """Main entry point to extract data from an uploaded PDF file."""
        content = await file.read()
        
        # Determine if text-based or scanned
        is_text_based = self._is_text_based(content)
        
        if is_text_based:
            logger.info("Detected text-based PDF")
            raw_text = self._extract_text_pdfplumber(content)
        else:
            logger.info("Detected scanned/image PDF. Attempting OCR.")
            raw_text = self._extract_text_ocr(content)
            
        return self._parse_extracted_text(raw_text)

    def _is_text_based(self, pdf_content: bytes) -> bool:
        """Heuristic to check if a PDF has extractable text."""
        if not pdf_plumber_available():
            return False
            
        try:
            with pdfplumber.open(io.BytesIO(pdf_content)) as pdf:
                # Check first page
                if not pdf.pages:
                    return False
                text = pdf.pages[0].extract_text()
                # If we get more than a few characters, it's likely text-based
                if text and len(text.strip()) > 50:
                    return True
        except Exception as e:
            logger.error(f"Error checking PDF type: {e}")
        
        return False

    def _extract_text_pdfplumber(self, pdf_content: bytes) -> str:
        """Extract text from a text-based PDF using pdfplumber."""
        if not pdf_plumber_available():
            raise RuntimeError("pdfplumber is required for text PDF extraction")
            
        full_text = []
        try:
            with pdfplumber.open(io.BytesIO(pdf_content)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text.append(text)
                    
                    # Also try to extract tables, converting them to text representation
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            # Filter out None values and join with spaces
                            row_text = " ".join([str(cell) for cell in row if cell is not None])
                            if row_text:
                                full_text.append(row_text)
                                
            return "\n".join(full_text)
        except Exception as e:
            logger.error(f"Failed to extract text using pdfplumber: {e}")
            raise Exception(f"Failed to process text PDF: {e}")

    def _extract_text_ocr(self, pdf_content: bytes) -> str:
        """Extract text from a scanned PDF using pdf2image and pytesseract."""
        if not ocr_available():
            raise RuntimeError("pdf2image and pytesseract are required for scanned PDF extraction")
            
        try:
            images = convert_from_bytes(pdf_content)
            full_text = []
            
            for i, image in enumerate(images):
                # Basic OCR
                text = pytesseract.image_to_string(image)
                full_text.append(text)
                
            return "\n".join(full_text)
        except Exception as e:
            logger.error(f"Failed to extract text using OCR: {e}")
            raise Exception(f"Failed to process scanned PDF: {e}")

    def _parse_extracted_text(self, text: str) -> Dict[str, Any]:
        """Parse raw text to find parameters and metadata."""
        extracted_data = {}
        missing_fields = []
        
        # Pre-process text (lowercase, normalize whitespace)
        norm_text = re.sub(r'\s+', ' ', text.lower())
        lines = text.split('\n')
        
        # 1. Extract Soil Parameters
        for param in self.SOIL_PARAMETERS:
            value = self._find_parameter_value(param, norm_text, lines)
            if value is not None:
                extracted_data[param] = value
            else:
                missing_fields.append(param)
                
        # 2. Extract Metadata (Basic implementation)
        metadata = self._extract_metadata(text, lines)
        extracted_data.update(metadata)
        
        # Calculate confidence score based on found parameters
        found_params = len(self.SOIL_PARAMETERS) - len(missing_fields)
        confidence_score = (found_params / len(self.SOIL_PARAMETERS)) * 100
        
        # Add metadata fields to missing if not found
        expected_metadata = ["farmer_name", "village", "district", "state", "crop"]
        for md in expected_metadata:
            if md not in metadata or not metadata[md]:
                missing_fields.append(md)
                
        return {
            "parameters": {k: v for k, v in extracted_data.items() if k in self.SOIL_PARAMETERS},
            "metadata": {k: v for k, v in extracted_data.items() if k not in self.SOIL_PARAMETERS},
            "confidence_score": confidence_score,
            "missing_fields": missing_fields,
            "raw_text_preview": text[:500] + "..." if len(text) > 500 else text
        }

    def _find_parameter_value(self, param_name: str, norm_text: str, lines: List[str]) -> float:
        """Attempt to find a numeric value for a given parameter."""
        # This is a basic regex approach. In a real scenario, this would be much more robust,
        # handling various table formats, units, etc.
        
        # Look for patterns like "pH : 7.2", "Nitrogen (N) 120"
        param_lower = param_name.lower()
        
        # Try to find parameter name aliases
        aliases = [k for k, v in self.PARAM_MAPPING.items() if v == param_name]
        search_terms = [param_lower] + aliases
        
        for term in search_terms:
            # Look for term followed by optional symbols/spaces and a number
            pattern = re.compile(rf'\b{re.escape(term)}\b[^0-9]*?([0-9]+\.?[0-9]*)\b', re.IGNORECASE)
            
            # Search line by line to reduce false positives across unrelated text
            for line in lines:
                match = pattern.search(line)
                if match:
                    try:
                        return float(match.group(1))
                    except ValueError:
                        continue
        return None

    def _extract_metadata(self, raw_text: str, lines: List[str]) -> Dict[str, str]:
        """Extract metadata like farmer name, location, crop."""
        metadata = {
            "farmer_name": None,
            "village": None,
            "district": None,
            "state": None,
            "crop": None
        }
        
        # Very basic regex extractions for demonstration
        for line in lines:
            line_lower = line.lower()
            if "name" in line_lower and "farmer" in line_lower:
                parts = re.split(r'[:\-]', line, maxsplit=1)
                if len(parts) > 1:
                    metadata["farmer_name"] = parts[1].strip()
                    
            if "village" in line_lower:
                parts = re.split(r'[:\-]', line, maxsplit=1)
                if len(parts) > 1:
                    metadata["village"] = parts[1].strip()
                    
            if "district" in line_lower:
                parts = re.split(r'[:\-]', line, maxsplit=1)
                if len(parts) > 1:
                    metadata["district"] = parts[1].strip()
                    
            if "state" in line_lower:
                parts = re.split(r'[:\-]', line, maxsplit=1)
                if len(parts) > 1:
                    metadata["state"] = parts[1].strip()
                    
            if "crop" in line_lower:
                parts = re.split(r'[:\-]', line, maxsplit=1)
                if len(parts) > 1:
                    metadata["crop"] = parts[1].strip()
                    
        return metadata

def pdf_plumber_available() -> bool:
    return pdfplumber is not None

def ocr_available() -> bool:
    return convert_from_bytes is not None and pytesseract is not None
