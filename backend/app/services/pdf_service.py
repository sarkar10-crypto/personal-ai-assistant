
from pypdf import PdfReader
from pathlib import Path


def read_pdf(file_path: str | Path) -> str:
    """
    Extract all readable text from a PDF file.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {pdf_path}")

    reader = PdfReader(str(pdf_path))

    extracted_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()

        if page_text:
            extracted_text.append(page_text)

    full_text = "\n".join(extracted_text).strip()

    if not full_text:
        raise ValueError("No readable text found in the PDF.")

    return full_text
