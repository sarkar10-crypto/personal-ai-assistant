
# from uuid import uuid4

# from qdrant_client import QdrantClient, models

# from app.core.config import (
#     QDRANT_URL,
#     QDRANT_API_KEY,
#     QDRANT_COLLECTION_NAME,
#     EMBEDDING_DIMENSION,
# )


# # Create the Qdrant client
# client = QdrantClient(
#     url=QDRANT_URL,
#     api_key=QDRANT_API_KEY,
#     timeout=30,
# )


# # def ensure_collection() -> None:
# #     """
# #     Check whether the collection exists.
# #     Create it automatically if it doesn't exist.
# #     """

# #     exists = client.collection_exists(
# #         collection_name=QDRANT_COLLECTION_NAME
# #     )

# #     if not exists:
# #         client.create_collection(
# #             collection_name=QDRANT_COLLECTION_NAME,
# #             vectors_config=models.VectorParams(
# #                 size=EMBEDDING_DIMENSION,
# #                 distance=models.Distance.COSINE,
# #             ),
# #         )

# #         print(
# #             f"Collection '{QDRANT_COLLECTION_NAME}' created successfully."
# #         )
# #     else:
# #         print(
# #             f"Collection '{QDRANT_COLLECTION_NAME}' already exists."
# #         )

# def ensure_collection() -> None:

#     # Check whether the collection exists
#     exists = client.collection_exists(
#         collection_name=QDRANT_COLLECTION_NAME
#     )

#     # Create collection if it does not exist
#     if not exists:

#         client.create_collection(
#             collection_name=QDRANT_COLLECTION_NAME,

#             vectors_config=models.VectorParams(
#                 size=EMBEDDING_DIMENSION,
#                 distance=models.Distance.COSINE
#             )
#         )

#         print(
#             f"Collection '{QDRANT_COLLECTION_NAME}' "
#             "created successfully."
#         )

#     else:
#         print(
#             f"Collection '{QDRANT_COLLECTION_NAME}' "
#             "already exists."
#         )

#     # NEW: Get existing collection information
#     collection_info = client.get_collection(
#         collection_name=QDRANT_COLLECTION_NAME
#     )

#     # NEW: Get existing payload indexes
#     payload_schema = collection_info.payload_schema or {}

#     # NEW: Fields that require keyword indexes
#     indexed_fields = ["source", "category"]

#     # NEW: Create indexes if they do not exist
#     for field in indexed_fields:

#         if field not in payload_schema:

#             client.create_payload_index(
#                 collection_name=QDRANT_COLLECTION_NAME,
#                 field_name=field,
#                 field_schema=models.PayloadSchemaType.KEYWORD,
#                 wait=True
#             )

#             print(f"Index created for '{field}'.")

#         else:
#             print(f"Index for '{field}' already exists.")


# def upsert_vectors(
#     texts: list[str],
#     embeddings: list[list[float]],
#     metadata: list[dict] | None = None,
# ) -> None:
#     """
#     Store text, embeddings and metadata in Qdrant.
#     """

#     if len(texts) != len(embeddings):
#         raise ValueError(
#             "Number of texts and embeddings must be equal."
#         )

#     if metadata is not None and len(metadata) != len(texts):
#         raise ValueError(
#             "Number of metadata records must match the texts."
#         )

#     if not texts:
#         return

#     points = []

#     for index, (text, embedding) in enumerate(
#         zip(texts, embeddings)
#     ):
#         if len(embedding) != EMBEDDING_DIMENSION:
#             raise ValueError(
#                 f"Expected {EMBEDDING_DIMENSION} dimensions, "
#                 f"received {len(embedding)}."
#             )

#         payload = {
#             "text": text,
#         }

#         if metadata is not None:
#             payload.update(metadata[index])

#         points.append(
#             models.PointStruct(
#                 id=str(uuid4()),
#                 vector=embedding,
#                 payload=payload,
#             )
#         )

#     client.upsert(
#         collection_name=QDRANT_COLLECTION_NAME,
#         points=points,
#         wait=True,
#     )

#     print(f"Successfully stored {len(points)} vectors.")


# def search_vectors(
#     query_embedding: list[float],
#     limit: int = 5,
# ) -> list[dict]:
#     """
#     Search Qdrant for information semantically similar
#     to the supplied query embedding.
#     """

#     if len(query_embedding) != EMBEDDING_DIMENSION:
#         raise ValueError(
#             f"Expected {EMBEDDING_DIMENSION} dimensions, "
#             f"received {len(query_embedding)}."
#         )

#     response = client.query_points(
#         collection_name=QDRANT_COLLECTION_NAME,
#         query=query_embedding,
#         limit=limit,
#         with_payload=True,
#     )

#     results = []

#     for point in response.points:
#         results.append(
#             {
#                 "id": str(point.id),
#                 "score": point.score,
#                 "payload": point.payload,
#             }
#         )

#     return results







from uuid import uuid4

from qdrant_client import QdrantClient, models

from app.core.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_COLLECTION_NAME,
    EMBEDDING_DIMENSION,
)


# ==========================================
# INITIALIZE QDRANT CLIENT
# ==========================================

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    timeout=30,
)


# ==========================================
# CREATE COLLECTION IF NOT EXISTS
# ==========================================

def ensure_collection() -> None:

    collection_exists = client.collection_exists(
        QDRANT_COLLECTION_NAME
    )

    if not collection_exists:

        client.create_collection(

            collection_name=(
                QDRANT_COLLECTION_NAME
            ),

            vectors_config=models.VectorParams(

                size=EMBEDDING_DIMENSION,

                distance=models.Distance.COSINE,
            ),
        )

        print(
            f"Collection created: "
            f"{QDRANT_COLLECTION_NAME}"
        )

    else:

        print(
            f"Collection already exists: "
            f"{QDRANT_COLLECTION_NAME}"
        )


    # --------------------------------------
    # ENSURE REQUIRED PAYLOAD INDEXES
    # --------------------------------------

    collection = client.get_collection(
        QDRANT_COLLECTION_NAME
    )

    payload_schema = collection.payload_schema or {}

    required_indexes = [
        "source",
        "category",
    ]

    for field_name in required_indexes:

        if field_name not in payload_schema:

            client.create_payload_index(

                collection_name=(
                    QDRANT_COLLECTION_NAME
                ),

                field_name=field_name,

                field_schema=(
                    models.PayloadSchemaType.KEYWORD
                ),

                wait=True,
            )

            print(
                f"Payload index created: "
                f"{field_name}"
            )


# ==========================================
# EXISTING: UPSERT VECTORS
# ==========================================

def upsert_vectors(
    texts: list[str],
    embeddings: list[list[float]],
    metadata: list[dict] | None = None,
) -> None:
    """
    General-purpose vector insertion.

    Retained for compatibility with previous
    tests and utility scripts.

    Production knowledge synchronization
    uses deterministic IDs instead.
    """

    if len(texts) != len(embeddings):

        raise ValueError(
            "Texts and embeddings count mismatch."
        )

    if (
        metadata is not None
        and len(metadata) != len(texts)
    ):

        raise ValueError(
            "Metadata count mismatch."
        )

    if not texts:
        return

    points = []

    for index, (text, embedding) in enumerate(
        zip(texts, embeddings)
    ):

        if len(embedding) != EMBEDDING_DIMENSION:

            raise ValueError(
                "Invalid embedding dimension."
            )

        payload = {}

        if metadata is not None:

            payload.update(
                metadata[index]
            )

        payload["text"] = text

        points.append(

            models.PointStruct(

                id=str(uuid4()),

                vector=embedding,

                payload=payload,
            )
        )

    client.upsert(

        collection_name=(
            QDRANT_COLLECTION_NAME
        ),

        points=points,

        wait=True,
    )

    print(
        f"Inserted {len(points)} vectors."
    )


# ==========================================
# EXISTING: SEARCH VECTORS
# ==========================================

def search_vectors(
    query_embedding: list[float],
    limit: int = 5,
    score_threshold: float | None = None,
    query_filter: models.Filter | None = None,
) -> list[dict]:
    """
    Perform semantic similarity search.
    """

    if len(query_embedding) != EMBEDDING_DIMENSION:

        raise ValueError(
            "Invalid query embedding dimension."
        )

    response = client.query_points(

        collection_name=(
            QDRANT_COLLECTION_NAME
        ),

        query=query_embedding,

        limit=limit,

        score_threshold=score_threshold,

        query_filter=query_filter,

        with_payload=True,

        with_vectors=False,
    )

    results = []

    for point in response.points:

        results.append({

            "id": str(point.id),

            "score": point.score,

            "payload": point.payload or {},
        })

    return results


# ==========================================
# NEW: GET EXISTING KNOWLEDGE POINTS
# ==========================================

def get_existing_knowledge_points(
    sources: list[str],
) -> dict:
    """
    Retrieve all records belonging to the
    specified knowledge sources.

    Uses pagination to support large collections.
    """

    if not sources:

        raise ValueError(
            "At least one source is required."
        )

    existing_points = {}

    offset = None

    source_filter = models.Filter(

        must=[

            models.FieldCondition(

                key="source",

                match=models.MatchAny(
                    any=sources
                ),
            )
        ]
    )

    while True:

        points, next_offset = client.scroll(

            collection_name=(
                QDRANT_COLLECTION_NAME
            ),

            scroll_filter=source_filter,

            limit=100,

            offset=offset,

            with_payload=True,

            with_vectors=False,
        )

        for point in points:

            existing_points[str(point.id)] = (
                point.payload or {}
            )

        if next_offset is None:
            break

        offset = next_offset

    return existing_points


# ==========================================
# NEW: UPSERT KNOWLEDGE POINTS
# ==========================================

def upsert_knowledge_points(
    points: list[models.PointStruct],
) -> None:
    """
    Insert or replace knowledge records
    using deterministic point IDs.
    """

    if not points:
        return

    client.upsert(

        collection_name=(
            QDRANT_COLLECTION_NAME
        ),

        points=points,

        wait=True,
    )


# ==========================================
# NEW: DELETE KNOWLEDGE POINTS
# ==========================================

def delete_knowledge_points(
    point_ids: list[str],
) -> None:
    """
    Delete only explicitly selected records.

    Never deletes the complete collection.
    """

    if not point_ids:
        return

    client.delete(

        collection_name=(
            QDRANT_COLLECTION_NAME
        ),

        points_selector=models.PointIdsList(
            points=point_ids,
        ),

        wait=True,
    )


# ==========================================
# NEW: COLLECTION INFORMATION
# ==========================================

def get_collection_information() -> dict:

    collection = client.get_collection(
        QDRANT_COLLECTION_NAME
    )

    return {

        "collection_name": (
            QDRANT_COLLECTION_NAME
        ),

        "status": str(collection.status),

        "points_count": collection.points_count,

        "indexed_vectors_count": (
            collection.indexed_vectors_count
        ),

        "payload_indexes": list(
            (collection.payload_schema or {}).keys()
        ),
    }


# ==========================================
# TEST VECTOR SERVICE
# ==========================================

if __name__ == "__main__":

    import json

    ensure_collection()

    information = get_collection_information()

    print("\nQDRANT COLLECTION INFORMATION\n")

    print(
        json.dumps(
            information,
            indent=2,
        )
    )
