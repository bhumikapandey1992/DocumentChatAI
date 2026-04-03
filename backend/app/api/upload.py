import os
import shutil
from pathlib import Path
import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core import UPLOAD_DIR
from app.db.models import Document, DocumentChunk
from app.db.database import get_db
from app.services.chunker import chunk_text
from app.services.embeddings import embed_texts
from app.services.parser import UnsupportedFileTypeError, parse_document

logger = logging.getLogger(__name__)
router = APIRouter()
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name")

    file_path = Path(UPLOAD_DIR) / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    logger.info(f"File uploaded: {file.filename}")

    try:
        text = parse_document(str(file_path))
        logger.info(f"Parsed text length for {file.filename}: {len(text)} characters")
    except UnsupportedFileTypeError as exc:
        file_path.unlink(missing_ok=True)
        logger.error(f"Unsupported file type: {file.filename}")
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    chunks = chunk_text(text)
    logger.info(f"Created {len(chunks)} chunks from {file.filename}")

    if not chunks:
        file_path.unlink(missing_ok=True)
        logger.error(f"No parsable text in {file.filename}")
        raise HTTPException(status_code=400, detail="Document has no parsable text")

    embeddings = embed_texts(chunks)
    logger.info(f"Generated {len(embeddings)} embeddings for {file.filename}")

    document = Document(filename=file.filename, file_path=str(file_path))
    db.add(document)
    db.flush()

    for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        db.add(
            DocumentChunk(
                document_id=document.id,
                chunk_index=idx,
                content=chunk,
                embedding=embedding,
            )
        )

    db.commit()
    logger.info(f"Document {document.id} stored successfully with {len(chunks)} chunks")

    return {
        "status": "success",
        "document_id": document.id,
        "filename": document.filename,
        "chunks_stored": len(chunks),
    }


@router.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    """Get all uploaded documents from the database"""
    documents = db.query(Document).all()
    logger.info(f"Retrieved {len(documents)} documents from database")

    result = []
    for doc in documents:
        chunk_count = db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).count()
        result.append(
            {
                "id": str(doc.id),
                "backendId": doc.id,
                "name": doc.filename,
                "size": "0 MB",  # We don't store file size, but it's not critical
                "type": doc.filename.split(".")[-1] if "." in doc.filename else "unknown",
                "uploadDate": doc.created_at.strftime("%Y-%m-%d") if doc.created_at else "unknown",
                "chunks_stored": chunk_count,
            }
        )

    return result
