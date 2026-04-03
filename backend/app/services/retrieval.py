from sqlalchemy.orm import Session
import numpy as np

from app.db.models import DocumentChunk
from app.services.embeddings import embed_text


def cosine_distance(a, b):
    return 1 - np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def retrieve_relevant_chunks(
    db: Session,
    query: str,
    document_id: int,
    limit: int = 5,
) -> list[DocumentChunk]:
    query_embedding = embed_text(query)

    rows = (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document_id)
        .all()
    )

    if not rows:
        return []

    # Compute distances
    distances = []
    for row in rows:
        # Convert JSON embedding back to numpy array if needed
        embedding = row.embedding
        if isinstance(embedding, list):
            embedding = np.array(embedding)
        dist = cosine_distance(query_embedding, embedding)
        distances.append((dist, row))

    # Sort by distance ascending
    distances.sort(key=lambda x: x[0])

    return [row for _, row in distances[:limit]]
