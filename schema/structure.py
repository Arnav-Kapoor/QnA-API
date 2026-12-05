from pydantic import BaseModel,Field
from typing import Annotated,List


class LLMGeneration(BaseModel):
    content:str=Field(...,description='Output of the LLM based on the prompt')
    confidence:float=Field(...,description='How sure the model is of the output generated (between 0 and 1)')


class QueryDocument(BaseModel):
    document_id:str=Field(...,description='Document id recieved from upload document endpoint')
    query:str=Field(...,description='Questions to be asked from the document uploaded')

class Register(BaseModel):
    username:str=Field(min_length=3)
    password:str=Field(min_length=8)

class Token(BaseModel):
    access_token:str
    token_type:str='bearer'

