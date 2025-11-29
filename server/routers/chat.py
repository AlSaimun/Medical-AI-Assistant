import os
from re import match
from fastapi import APIRouter, Form
from typing import List, Optional
from pydantic import Field
from pinecone import Pinecone
from fastapi.responses import JSONResponse
from logger import logger
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_huggingface import HuggingFaceEmbeddings
from modules.llm import get_llm_chain


router = APIRouter()

@router.post("/chat")
async def chat(query: str=Form(...)):
    try:
        logger.info(f"Received chat query: {query}")
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index = pc.Index("medical-hf-index")
        embed_model = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        embedded_query = embed_model.embed_query(query)
        res = index.query(vector=embedded_query, top_k=3, include_metadata=True)

        docs = [
            Document(
                page_content=match["metadata"].get("text", ""),
                metadata=match["metadata"]
            ) for match in res["matches"]
        ]
        class SimpleRetriever(BaseRetriever):
            tags: Optional[List[str]] = Field(default_factory=list)
            metadata: Optional[dict] = Field(default_factory=dict)

            def __init__(self, documents: List[Document]):
                super().__init__()
                self._docs = documents

            def _get_relevant_documents(self, query: str) -> List[Document]:
                return self._docs
        
        retriever = SimpleRetriever(documents=docs)
        chain = get_llm_chain(retriever)
        result = chain({"query": query})

        logger.info(f"Chat response generated successfully.")
        return result
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        return JSONResponse({"error": str(e)}, status_code=500)