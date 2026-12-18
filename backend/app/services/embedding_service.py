
# from sentence_transformers import SentenceTransformer

# from app.core.config import EMBEDDING_MODEL


# # Load the embedding model once when this module is imported.
# embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# def generate_embedding(text: str) -> list[float]:
#     """
#     Convert text into a 384-dimensional embedding vector.
#     """

#     if not text or not text.strip():
#         raise ValueError("Cannot generate embedding for empty text.")

#     embedding = embedding_model.encode(
#         text,
#         normalize_embeddings=True
#     )

#     return embedding.tolist()


# def generate_embeddings(texts: list[str]) -> list[list[float]]:
#     """
#     Convert multiple text chunks into embedding vectors.
#     """

#     if not texts:
#         return []

#     if any(not text.strip() for text in texts):
#         raise ValueError("Text list contains an empty item.")

#     embeddings = embedding_model.encode(
#         texts,
#         normalize_embeddings=True,
#         batch_size=32,
#         show_progress_bar=True
#     )

#     return embeddings.tolist()




import math

from functools import lru_cache
from threading import Lock

from app.core.config import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
)


# NEW: Prevent multiple requests from initializing
# the embedding model simultaneously.
_model_lock = Lock()


# NEW: Prevent concurrent embedding inference
# from increasing peak memory consumption.
_inference_lock = Lock()


# NEW: Cache a single model instance.
@lru_cache(maxsize=1)
def _load_embedding_model():
    """
    Initialize the FastEmbed model using ONNX Runtime.

    The model is loaded only when required.
    """

    # Lazy import avoids loading the inference
    # runtime during FastAPI startup.
    from fastembed import TextEmbedding

    return TextEmbedding(
        model_name=EMBEDDING_MODEL,
        threads=1,
    )


def get_embedding_model():
    """
    Return the cached embedding model.

    The lock prevents duplicate initialization.
    """

    with _model_lock:
        return _load_embedding_model()


def validate_embedding(vector: list[float]) -> None:
    """
    Validate embedding dimensions and numeric values.
    """

    if len(vector) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {len(vector)}."
        )

    if not all(math.isfinite(value) for value in vector):
        raise ValueError(
            "Embedding contains invalid numeric values."
        )


def generate_embedding(text: str) -> list[float]:
    """
    Generate an embedding for a single text.

    Used primarily for user questions.
    """

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    model = get_embedding_model()

    with _inference_lock:

        embedding = next(
            model.embed(
                [text],
                batch_size=1,
            )
        )

    vector = embedding.tolist()

    validate_embedding(vector)

    return vector


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:
    """
    Generate embeddings for multiple knowledge chunks.

    Used during knowledge synchronization.
    """

    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError(
            "Text list contains an empty item."
        )

    model = get_embedding_model()

    with _inference_lock:

        embeddings = [
            embedding.tolist()
            for embedding in model.embed(
                texts,
                batch_size=4,
            )
        ]

    if len(embeddings) != len(texts):
        raise RuntimeError(
            "Embedding count does not match input count."
        )

    for vector in embeddings:
        validate_embedding(vector)

    return embeddings


# Independent testing
if __name__ == "__main__":

    text = "Dayal is a full-stack software developer."

    vector = generate_embedding(text)

    print("Embedding generated successfully.")
    print("Model:", EMBEDDING_MODEL)
    print("Dimension:", len(vector))
    print("First five values:", vector[:5])

