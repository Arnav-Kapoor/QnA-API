import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from pathlib import PurePath
from typing import Annotated

from docx.opc.exceptions import PackageNotFoundError
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from pypdf.errors import PyPdfError

from model.generation import generate, stream
from rag.document_processor import extract_docx, extract_pdf
from rag.vector_store import VectorStore
from schema.structure import QueryDocument
from src.auth_with_jwt import current_user

# from qna_bot.src.auth_with_api_keys import current_user
from src.auth_with_jwt import router as auth_router

logger=logging.getLogger('uvicorn.error')

# User=Annotated[str,Depends(current_user)]


MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB
EXTRACTORS = {".pdf": extract_pdf, ".docx": extract_docx}



vectorstore=VectorStore()


async def cleanup_loop():
    while True:
        await asyncio.to_thread(vectorstore.purge_expired)
        await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app:FastAPI):
    task=asyncio.create_task(cleanup_loop())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task

app=FastAPI(lifespan=lifespan)
app.include_router(auth_router)

@app.get('/')
def home():
    return {'message':'QnA Bot API'}


@app.post('/upload_document',dependencies=[Depends(current_user)])
async def upload_document(file:Annotated[UploadFile,File(description='File required for QnA')]):

    name=file.filename or "upload"
    ext=PurePath(name).suffix.lower()
    extractor=EXTRACTORS.get(ext)

    if extractor is None:
        raise HTTPException(status_code=400,detail='Unsupported file type')

    data = await file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(413, "File too large (max 10 MB)")

    try:
        text = await asyncio.to_thread(extractor,data)
    except (PyPdfError, PackageNotFoundError, KeyError, ValueError):
        raise HTTPException(400,"File could not be read")

    if not text.page_content:
        raise HTTPException(422, "No extractable text (scanned PDF? it needs OCR)")

    # print("TEXT: ",text)
    collection_id=await vectorstore.create_store(text)
    # print(collection_id.name)

    return JSONResponse(status_code=200,content={'document_id':collection_id.name})


@app.post('/query_document',dependencies=[Depends(current_user)])
async def query_document(input:QueryDocument):

    try:
        rag_response=await vectorstore.query_store(input.query,input.document_id)
    except KeyError:
        raise HTTPException(404,'Dcoument id not found')

    try:
        response=await generate(input.query,rag_response)
    except Exception:
        logger.exception('generation failed')
        raise HTTPException(502,"Reponse generation failed")

    return JSONResponse(status_code=200,content=response)

@app.post('/stream',dependencies=[Depends(current_user)])
async def stream_response(input:QueryDocument):
    try:
        rag_response=await vectorstore.query_store(input.query,input.document_id)
    except KeyError:
        return HTTPException(404,'Dcoument id not found')

    return StreamingResponse(stream(input.query,rag_response),media_type="text/plain",)




#add pydantic - done
#add streaming o/p - done
#remove vectorstore after session ends - done
#add authentication - basic api key - done
#add authentication - JWT and OAuth - done
#containerization - done
#ci - done
# cd - done
#host
    
    





