import secrets
import os

from fastapi import Depends,HTTPException
from fastapi.security import APIKeyHeader

api_key_header=APIKeyHeader(name='X-API-KEY',auto_error=False)

def _load_users():
    pairs=[{pair.split(':')[0]:pair.split(':')[1]} for pair in os.getenv('RAG_API_KEYS').split(',')]

    return {list(pair.keys())[0]:list(pair.values())[0] for pair in pairs}

USERS=_load_users()

def current_user(key:str|None=Depends(api_key_header)):
    if key:
        for user, expected in USERS.items():
            if secrets.compare_digest(key, expected):   # constant-time comparison
                return user
    raise HTTPException(401, "Invalid or missing API key", headers={"WWW-Authenticate": "ApiKey"})

