from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew
from crewai.tools import tool
from pinecone import Pinecone
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv() 

PINECONE_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
INDEX_NAME = "n8ntest" # الاسم اللي أنت عملته في موقع بينكون

pc = Pinecone(api_key=PINECONE_KEY)
index = pc.Index(INDEX_NAME)
ai = OpenAI(api_key=OPENAI_KEY)





class RagToolInput(BaseModel):
    """Input schema for RagTool."""
    query: str = Field(..., description="The technician's question or the specific text to search for within the maintenance documents.")


# 3. Build the professional tool using BaseTool
class RagTool(BaseTool):
    name: str = "Cloud Maintenance Documentation Search Tool"
    description: str = (
        "Highly useful for searching through maintenance manuals, Standard Operating Procedures (SOPs), "
        "and technical instructions uploaded to the cloud. Always use this tool when the technician asks "
        "about equipment failures, troubleshooting steps, operation procedures, or maintenance details."
    )
    args_schema: Type[BaseModel] = RagToolInput

    def _run(self, query: str) -> str:
        # A. Convert the query into embeddings using OpenAI
        query_response = ai.embeddings.create(
            input=[query],
            model="text-embedding-3-small"
        )
        query_vector = query_response.data[0].embedding
        
        # B. Query Pinecone to retrieve the top 3 most relevant chunks
        search_results = index.query(
            vector=query_vector,
            top_k=3,
            include_metadata=True
        )
        
        # C. Extract original texts and their source file names
        found_texts = []
        for match in search_results['matches']:
            text = match['metadata']['text']
            source = match['metadata'].get('source_file', 'unknown')
            found_texts.append(f"[Source: {source}]\n{text}")
            
        # D. Combine results and return them to the Agent
        if found_texts:
            return "\n\n---\n\n".join(found_texts)
        else:
            return "No relevant information found regarding this query in the cloud documents."