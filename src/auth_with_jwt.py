import asyncio
import os
from contextlib import closing
import sqlite3
from datetime import datetime,timedelta,timezone
from typing import Annotated

import jwt
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from fastapi import HTTPException,APIRouter,Depends
from pwdlib import PasswordHash
from schema.structure import Register,Token

SECRET_KEY=os.environ['JWT_SECRET']
ALGORITHM='HS256'
TOKEN_MINUTES=30
DB_PATH=os.getenv('USERS_DB','users.db')

password_hash=PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy-password")
oauth2_scheme=OAuth2PasswordBearer(tokenUrl='/auth/login')
router=APIRouter(prefix='/auth',tags=['auth'])
UNAUTHORIZED = {"WWW-Authenticate": "Bearer"}

def _db()->sqlite3.Connection:
    conn=sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT NOT NULL)")

    return conn


def get_user_hash(username:str)->str|None:
    with closing(_db()) as conn:
        row=conn.execute("SELECT password_hash from users WHERE username=?",(username,)).fetchone()

    return row[0] if row else None


def create_user(username:str,pwd_hash:str)->bool:
    try:
        with closing(_db()) as conn,conn:
            conn.execute("INSERT INTO users VALUES (?,?)",(username,pwd_hash))
        return True
    except sqlite3.IntegrityError:
        return False

def create_access_token(username:str)->str:
    now=datetime.now(timezone.utc)
    payload={"sub":username,"iat":now,"exp":now+timedelta(minutes=TOKEN_MINUTES)}

    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

async def current_user(token:Annotated[str,Depends(oauth2_scheme)])->str:
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(401,"Invalid or expired token",headers=UNAUTHORIZED)

    username=payload.get('sub')
    if not username:
        raise HTTPException(401,"Invalid or expired token",headers=UNAUTHORIZED)

    return username


@router.post('/register',status_code=201)
async def register(body:Register):
    username=body.username.lower()
    passowrd=body.password
    pwd_hash=await asyncio.to_thread(password_hash.hash,passowrd)

    if not await asyncio.to_thread(create_user,username,pwd_hash):
        raise HTTPException(409,"Username not available")

    return {"username":username}

@router.post('/login',response_model=Token)
async def login(form:Annotated[OAuth2PasswordRequestForm,Depends()]):
    username=form.username.lower()
    stored=await asyncio.to_thread(get_user_hash,username)

    ok = await asyncio.to_thread(password_hash.verify, form.password, stored or DUMMY_HASH)
    if not stored or not ok:
        raise HTTPException(401, "Incorrect username or password", headers=UNAUTHORIZED)
    
    return Token(access_token=create_access_token(username)) 