import jwt
import src.auth_with_jwt as auth_module
from conftest import TEST_USER
from datetime import datetime,timedelta,timezone

QUERY={'query':'what is the document about','document_id':'0'*32}

def test_register_creates_user(client):
    r=client.post('/auth/register',json=TEST_USER)

    assert r.status_code==201

def test_register_duplicate_username(client):
    client.post('/auth/register',json=TEST_USER)
    r=client.post('/auth/register',json=TEST_USER)

    assert r.status_code==409

def test_register_password_too_short(client):
    r=client.post('/auth/register',json={'username':'username','password':'short'})

    assert r.status_code==422

def test_login_returns_bearer_token(client):
    client.post('/auth/register',json=TEST_USER)
    r=client.post('/auth/login',data=TEST_USER)
    assert r.status_code==200
    assert r.json()['token_type']=='bearer'
    assert r.json()['access_token']

def test_login_wrong_password(client):
    client.post('/auth/register',json=TEST_USER)
    r=client.post('/auth/login',data={'username':'JohnDoe','password':'wrong-password'})

    assert r.status_code==401

def test_login_unknown_user_gives_Same_error(client):
    r=client.post('/auth/login',data={"username": "nobody", "password": "whatever-123"})

    assert r.status_code==401
    assert r.json()['detail']=='Incorrect username or password'


def test_no_token_rejected(client):
    assert client.post('/query_document',json=QUERY).status_code==401

def test_garbage_token_rejected(client):
    r=client.post('/query_document',json=QUERY,headers={'Authorization':'Bearer abc.def.ghi'})
    assert r.status_code==401

def test_valid_token_accepted(client,auth):
    r=client.post('/query_dcoument',json=QUERY,headers=auth)

    assert r.status_code!=401

def test_home_is_public(client):
    assert client.get('/').status_code==200

def test_expired_token_rejected(client):
    past=datetime.now(timezone.utc) -timedelta(minutes=5)
    token=jwt.encode({'sub':'JohnDoe','exp':past},auth_module.SECRET_KEY,algorithm="HS256")
    r=client.post('/query_document',json=QUERY,headers={"Authorization":f"Bearer {token}"})
    assert r.status_code==401

def test_token_signed_with_wrong_secret_rejected(client):
    soon=datetime.now(timezone.utc) + timedelta(minutes=5)
    token=jwt.encode({'sub':'JohnDoe','exp':soon},'some-other-secret',algorithm='HS256')
    r=client.post('/query_document',json=QUERY,headers={'Authorization':f'Bearer {token}'})
    assert r.status_code==401

def test_token_without_subject_rejected(client):
    soon=datetime.now(timezone.utc)+timedelta(minutes=5)
    token=jwt.encode({'exp':soon},auth_module.SECRET_KEY,algorithm="HS256")
    r=client.post('/query_document',json=QUERY,headers={'Authorization':f'Bearer {token}'})
    assert r.status_code==401

def test_edited_payload_rejected(client,auth):
    token=auth['Authorization'].split()[1]
    header,payload,signature=token.split(".")
    tampered=".".join([header,payload[:-2]+("AA" if payload[:-2]!="AA" else "BB"),signature])
    r=client.post("/query_document",json=QUERY,headers={"Authorization":f"Bearer {tampered}"})
    assert r.status_code==401

    

