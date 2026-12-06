import os

os.environ.setdefault('JWT_SECRET','test-key-'+'x'*32)
os.environ.setdefault('GOOGLE_API_KEY','test-gemini-key')


import pytest
from fastapi.testclient import TestClient
from langchain_community.embeddings import DeterministicFakeEmbedding

import app as app_module
import src.auth_with_jwt as auth_module

TEST_USER={'username':'JohnDoe','password':'test-password'}

@pytest.fixture(autouse=True)
def fake_llm(monkeypatch):
    async def fake_generate(query:str,rag_response:str):
        return {'content':'test answer'}

    async def fake_stream(query:str,rag_response:str):
        for response in ['test','stream']:
            yield response

    monkeypatch.setattr(app_module,"generate",fake_generate)
    # monkeypatch.setattr(app_module.generation,"llm",None)
    monkeypatch.setattr(app_module,"stream",fake_stream)

@pytest.fixture(autouse=True)
def isolated_store(tmp_path,monkeypatch):
    monkeypatch.setattr(app_module.vectorstore,"BASE",str(tmp_path))
    monkeypatch.setattr(app_module.vectorstore,"embeddings",DeterministicFakeEmbedding(size=32))


@pytest.fixture
def client():
    return TestClient(app_module.app)

@pytest.fixture(autouse=True)
def isolated_users_db(tmp_path,monkeypatch):
    monkeypatch.setattr(auth_module,"DB_PATH",str(tmp_path/"users.db"))


def register_and_login(client,username,password):
    client.post('/auth/register',json={'username':username,'password':password})
    r=client.post('/auth/login',data={'username':username,'password':password})

    return {'Authorization':f"Bearer {r.json()['access_token']}"}

@pytest.fixture
def auth(client):
    return register_and_login(client,**TEST_USER)



