from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging

from app.db.database import get_db
from app.schemas import ChatRequest, ChatResponse, SourceChunk
from app.services.chat import answer_with_context
from app.services.retrieval import retrieve_relevant_chunks

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    logger.info(f"Chat request - Document ID: {payload.document_id}, Question: {payload.question}")

    hits = retrieve_relevant_chunks(
        db=db,
        query=payload.question,
        document_id=payload.document_id,
        limit=payload.top_k,
    )

    logger.info(f"Retrieved {len(hits)} chunks for document {payload.document_id}")

    context = [item.content for item in hits]
    answer = answer_with_context(payload.question, context)

    sources = [
        SourceChunk(
            document_id=item.document_id,
            chunk_id=item.id,
            chunk_index=item.chunk_index,
            content=item.content,
        )
        for item in hits
    ]

    logger.info(f"Generated answer with {len(sources)} sources")
    return ChatResponse(answer=answer, sources=sources)
