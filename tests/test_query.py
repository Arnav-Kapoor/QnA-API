from io import BytesIO

from docx import Document


def make_docx(text:str)->bytes:
    buf=BytesIO()
    d=Document()
    d.add_paragraph(text)
    d.save(buf)
    return buf.getvalue()

def upload(client,auth):
    r=client.post('/upload_document',headers=auth,files={'file':('a.docx',make_docx("this is a test document"),"application/octet-stream")})

    return r.json()['document_id']

def test_ask_multiple_questions_same_doc(client,auth):
    doc_id=upload(client,auth)

    for q in ['what is the document about','is this a test document']:
        r=client.post('/query_document',headers=auth,json={'query':q,'document_id':doc_id})
        assert r.status_code==200

def test_unknown_document(client,auth):
    r=client.post('/query_document',headers=auth,json={'query':'anything','document_id':'0'*32})
    assert r.status_code==404

def test_stream(client,auth):
    doc_id = upload(client, auth)
    r = client.post("/stream", headers=auth, json={"query": "document?", "document_id": doc_id})
    assert r.text == "teststream"