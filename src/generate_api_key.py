import secrets
import os
from dotenv import set_key,unset_key

ENV_PATH='../.env'

def generate_api_key(user:str):
    key=secrets.token_urlsafe(32)
    existing_key=os.getenv('RAG_API_KEYS')

    if not existing_key:
        existing_key=f'{user}:{key}'
    else:
        existing_key+=f',{user}:{key}'

    set_key(ENV_PATH,'RAG_API_KEYS',existing_key)

    return key