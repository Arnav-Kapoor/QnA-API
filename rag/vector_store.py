from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from uuid import uuid1
from langchain_core.documents import Document
from typing import List
import time
import os
from pathlib import Path
import shutil

class VectorStore():
    def __init__(self):
        self.splitter=RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200,length_function=len)
        self.embeddings=SentenceTransformerEmbeddings(model_name='all-MiniLM-L6-v2')
        self.name=uuid1().hex+f"_{time.time()}"
        self.BASE=os.getenv('VECTORSTORE_DIR')
        self.ttl=8*3600

    async def create_store(self,docs:Document):
        self.vectorstore=Chroma(collection_name=self.name,embedding_function=self.embeddings,
                                        persist_directory=f'{self.BASE}/{self.name}')
        split_docs= self.splitter.split_documents([docs])
        await self.vectorstore.aadd_documents(split_docs,metadata={'store_created_at':time.time()})

        return self.vectorstore._collection

    async def query_store(self,query:str,collection_id:str,k:int=5)->List[str]:
        if not (Path(self.BASE) / collection_id).is_dir():
            raise KeyError(collection_id)
        vectorstore=Chroma(collection_name=collection_id,embedding_function=self.embeddings,
                                persist_directory=f'{self.BASE}/{collection_id}')
        
        response=await vectorstore.amax_marginal_relevance_search(query,k=k)

        content=[document.page_content for document in response]

        return content

    def purge_expired(self):
        if not Path(self.BASE).exists:
            return

        now=time.time()
        for folder in Path(self.BASE).iterdir():
            if not folder.is_dir():
                continue
            collection_time=float(folder.name.split('_')[1])
            print("collection: ",folder.name)
            lifetime=now-collection_time

            if lifetime>self.ttl:
                print("lifetime: ",lifetime,"ttl: ",self.ttl)
                shutil.rmtree(self.BASE + "/" + folder.name,ignore_errors=True)




