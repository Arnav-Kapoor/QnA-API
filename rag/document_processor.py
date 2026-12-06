from io import BytesIO

from docx import Document as ProcessDocument
from langchain_core.documents import Document
from pypdf import PdfReader


def extract_pdf(data:bytes)->Document:
    reader=PdfReader(BytesIO(data))

    return Document(page_content="\n".join(page.extract_text() or "" for page in reader.pages))


def extract_docx(data:bytes)->Document:
    doc=ProcessDocument(BytesIO(data))

    parts=[p.text for p in doc.paragraphs]

    for table in doc.tables:
        for row in table.rows:
            parts.append("|".join(cell.text for cell in row.cells))

    return Document(page_content="\n".join(parts))
