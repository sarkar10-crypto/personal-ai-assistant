
from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL


# Load the embedding model once when this module is imported.
embedding_model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a 384-dimensional embedding vector.
    """

    if not text or not text.strip():
        raise ValueError("Cannot generate embedding for empty text.")

    embedding = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert multiple text chunks into embedding vectors.
    """

    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Text list contains an empty item.")

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True,
        batch_size=32,
        show_progress_bar=True
    )

    return embeddings.tolist()
