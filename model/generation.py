from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
import os
from dotenv import load_dotenv
from schema.structure import LLMGeneration

load_dotenv()

# os.environ['GOOGLE_API_KEY']=os.getenv('GOOGLE_API_KEY')
llm=init_chat_model('google_genai:gemini-3.1-flash-lite')

async def generate(query:str,rag_response:str):
    prompt=f"""You are a helpful chatbot and your job is to give the correct answer only on
      the context provided to you. Make sure the answer is relevant to the query provided, if there does not exist any answer in the context 
      just say so, do not assume any answer
      
      QUERY:{query}
      CONTEXT:{rag_response}
      """

    response=await llm.with_structured_output(LLMGeneration).ainvoke(prompt)

    return response.model_dump()

async def stream(query:str,rag_response:str):
    prompt=f"""You are a helpful chatbot and your job is to give the correct answer only on
      the context provided to you. Make sure the answer is relevant to the query provided, if there does not exist any answer in the context 
      just say so, do not assume any answer
      
      QUERY:{query}
      CONTEXT:{rag_response}
      """

    async for chunk in llm.with_structured_output(LLMGeneration).astream(prompt):
        yield chunk.content

    