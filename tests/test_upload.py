from io import BytesIO

from docx import Document


def make_docx(text:str)->bytes:
    buf=BytesIO()
    d=Document()
    d.add_paragraph(text)
    d.save(buf)
    return buf.getvalue()

def test_upload_doc_returns_id(client,auth):
    r=client.post('/upload_document',headers=auth,files={'file':("a.docx",make_docx("this is a test docx"),'application/octet-stream')})

    assert r.status_code==200
    assert "document_id" in r.json()

def test_unsupported_type(client,auth):
    r=client.post('/upload_document',headers=auth,files={'file':('a.txt',"this is a test text file","text/plain")})

    assert r.status_code==400

def test_file_too_large(client,auth):
    big=b"x"*(10*1024*1024+1)
    r=client.post('/upload_document',headers=auth,files={'file':('a.pdf',big,'application/pdf')})

    assert r.status_code==413

def test_empty_docx(client,auth):
    r=client.post('/upload_document',headers=auth,files={'file':('a.docx',make_docx(""),"application/octet-stream")})

    assert r.status_code==422

