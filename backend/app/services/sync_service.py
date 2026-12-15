
import argparse
import json
import math

from datetime import datetime, timezone
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import models

from app.core.config import (
    RESUME_PDF_PATH,
    PROFILE_JSON_PATH,
    SYNC_STATE_PATH,
    SYNC_BATCH_SIZE,
    KNOWLEDGE_SCHEMA_VERSION,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
    QDRANT_COLLECTION_NAME,
)

from app.services.hash_service import (
    generate_file_hash,
)

from app.services.knowledge_service import (
    load_all_knowledge,
    write_json_atomic,
)

from app.services.vector_service import (
    client,
    ensure_collection,
    get_existing_knowledge_points,
    upsert_knowledge_points,
    delete_knowledge_points,
)


# ==========================================
# APPROVED KNOWLEDGE SOURCES
# ==========================================

MANAGED_SOURCES = [
    "resume",
    "profile",
]


# ==========================================
# GENERATE VERSIONED VECTOR ID
# ==========================================

def generate_sync_point_id(
    chunk: dict,
) -> str:
    """
    Generate a deterministic UUID using
    knowledge content and embedding configuration.
    """

    identity = {

        "schema_version": (
            KNOWLEDGE_SCHEMA_VERSION
        ),

        "embedding_model": EMBEDDING_MODEL,

        "embedding_dimension": (
            EMBEDDING_DIMENSION
        ),

        "source": chunk["source"],

        "category": chunk["category"],

        "text": chunk["text"],
    }

    serialized_identity = json.dumps(

        identity,

        sort_keys=True,

        ensure_ascii=False,

        separators=(",", ":"),
    )

    return str(
        uuid5(
            NAMESPACE_URL,
            serialized_identity,
        )
    )


# ==========================================
# GET CURRENT FILE HASHES
# ==========================================

def get_source_hashes() -> dict:

    return {

        "resume": generate_file_hash(
            RESUME_PDF_PATH
        ),

        "profile": generate_file_hash(
            PROFILE_JSON_PATH
        ),
    }


# ==========================================
# PREPARE DESIRED KNOWLEDGE POINTS
# ==========================================

def prepare_desired_points(
    chunks: list[dict],
) -> dict:
    """
    Create a dictionary of desired records.

    Identical IDs automatically eliminate
    duplicate knowledge chunks.
    """

    desired_points = {}

    for chunk in chunks:

        if chunk["source"] not in MANAGED_SOURCES:

            raise ValueError(
                "Unapproved knowledge source."
            )

        point_id = generate_sync_point_id(
            chunk
        )

        payload = {

            **chunk,

            "embedding_model": (
                EMBEDDING_MODEL
            ),

            "embedding_dimension": (
                EMBEDDING_DIMENSION
            ),

            "schema_version": (
                KNOWLEDGE_SCHEMA_VERSION
            ),
        }

        desired_points[point_id] = payload

    return desired_points


# ==========================================
# BATCH PROCESSING
# ==========================================

def create_batches(
    items: list,
    batch_size: int,
):

    if batch_size <= 0:

        raise ValueError(
            "Batch size must be positive."
        )

    for index in range(
        0,
        len(items),
        batch_size,
    ):

        yield items[
            index:index + batch_size
        ]


# ==========================================
# VALIDATE COLLECTION CONFIGURATION
# ==========================================

def validate_collection() -> None:

    collection = client.get_collection(
        QDRANT_COLLECTION_NAME
    )

    vectors = (
        collection.config.params.vectors
    )

    if not isinstance(
        vectors,
        models.VectorParams,
    ):

        raise ValueError(
            "Unexpected vector configuration. "
            "Expected one unnamed dense vector."
        )

    if vectors.size != EMBEDDING_DIMENSION:

        raise ValueError(
            f"Collection dimension: {vectors.size}. "
            f"Expected: {EMBEDDING_DIMENSION}."
        )

    if vectors.distance != models.Distance.COSINE:

        raise ValueError(
            "Collection must use cosine similarity."
        )


# ==========================================
# VERIFY KNOWLEDGE PAYLOAD
# ==========================================

def payload_matches(
    existing_payload: dict,
    desired_payload: dict,
) -> bool:

    return all(

        existing_payload.get(key) == value

        for key, value in desired_payload.items()
    )


# ==========================================
# VERIFY DESIRED KNOWLEDGE RECORDS
# ==========================================

def verify_desired_points(
    desired_points: dict,
    actual_points: dict,
) -> None:

    invalid_ids = []

    for point_id, desired_payload in (
        desired_points.items()
    ):

        actual_payload = actual_points.get(
            point_id
        )

        if actual_payload is None:

            invalid_ids.append(point_id)

            continue

        if not payload_matches(
            actual_payload,
            desired_payload,
        ):

            invalid_ids.append(point_id)

    if invalid_ids:

        raise RuntimeError(
            f"{len(invalid_ids)} desired records "
            "are missing or invalid."
        )


# ==========================================
# MAIN SYNCHRONIZATION ENGINE
# ==========================================

def synchronize_knowledge(
    dry_run: bool = False,
    force_parse: bool = False,
) -> dict:

    print("\n" + "=" * 60)

    print("ASK DK - KNOWLEDGE SYNCHRONIZATION")

    print("=" * 60)

    if dry_run:

        print("MODE: DRY RUN")

    else:

        print("MODE: APPLY CHANGES")


    # --------------------------------------
    # STEP 1: CAPTURE SOURCE HASHES
    # --------------------------------------

    source_hashes = get_source_hashes()


    # --------------------------------------
    # STEP 2: LOAD PROFESSIONAL KNOWLEDGE
    # --------------------------------------

    chunks = load_all_knowledge(

        force_parse=force_parse,

        write_cache=not dry_run,
    )

    desired_points = prepare_desired_points(
        chunks
    )

    if not desired_points:

        raise ValueError(
            "No desired knowledge records found."
        )

    # Verify that files were not changed
    # while extracting knowledge.

    if get_source_hashes() != source_hashes:

        raise RuntimeError(
            "Knowledge files changed during "
            "preparation. Run synchronization again."
        )


    # --------------------------------------
    # STEP 3: READ EXISTING QDRANT RECORDS
    # --------------------------------------

    collection_exists = client.collection_exists(
        QDRANT_COLLECTION_NAME
    )

    if collection_exists:

        validate_collection()

        existing_points = (
            get_existing_knowledge_points(
                MANAGED_SOURCES
            )
        )

    else:

        existing_points = {}


    # --------------------------------------
    # STEP 4: COMPARE RECORD IDENTITIES
    # --------------------------------------

    existing_ids = set(
        existing_points.keys()
    )

    desired_ids = set(
        desired_points.keys()
    )


    # Records that need to be inserted.

    new_ids = desired_ids - existing_ids


    # Records that no longer belong to
    # the current professional knowledge.

    stale_ids = existing_ids - desired_ids


    # Records present in both collections.

    shared_ids = existing_ids & desired_ids


    # Identify records whose payload is
    # missing or does not match.

    repair_ids = {

        point_id

        for point_id in shared_ids

        if not payload_matches(

            existing_points[point_id],

            desired_points[point_id],
        )
    }


    # Records that can be reused.

    unchanged_ids = shared_ids - repair_ids


    # Combine new and repair records.

    upsert_ids = sorted(
        new_ids | repair_ids
    )


    # --------------------------------------
    # STEP 5: PREPARE SYNCHRONIZATION REPORT
    # --------------------------------------

    report = {

        "mode": (
            "dry_run"
            if dry_run
            else "apply"
        ),

        "existing_records": len(
            existing_ids
        ),

        "desired_records": len(
            desired_ids
        ),

        "new_records": len(
            new_ids
        ),

        "records_to_repair": len(
            repair_ids
        ),

        "unchanged_records": len(
            unchanged_ids
        ),

        "stale_records": len(
            stale_ids
        ),

        "embeddings_required": len(
            upsert_ids
        ),

        "source_hashes": source_hashes,
    }

    print("\nSYNCHRONIZATION PLAN\n")

    print(
        json.dumps(
            report,
            indent=2,
        )
    )


    # --------------------------------------
    # STEP 6: DRY-RUN MODE
    # --------------------------------------

    if dry_run:

        print(
            "\nDry run completed successfully."
        )

        print(
            "No Qdrant records were modified."
        )

        return report


    # --------------------------------------
    # STEP 7: ENSURE COLLECTION EXISTS
    # --------------------------------------

    ensure_collection()

    validate_collection()


    # --------------------------------------
    # STEP 8: GENERATE AND INSERT EMBEDDINGS
    # --------------------------------------

    inserted_count = 0

    if upsert_ids:

        # Lazy import:
        # Avoid loading the embedding model
        # when no embeddings are required.

        from app.services.embedding_service import (
            generate_embeddings,
        )

        for batch_ids in create_batches(

            upsert_ids,

            SYNC_BATCH_SIZE,
        ):

            texts = [

                desired_points[point_id]["text"]

                for point_id in batch_ids
            ]

            print(
                f"\nGenerating {len(texts)} embeddings..."
            )

            embeddings = generate_embeddings(
                texts
            )

            if len(embeddings) != len(batch_ids):

                raise RuntimeError(
                    "Embedding count mismatch."
                )

            points = []

            for point_id, embedding in zip(

                batch_ids,

                embeddings,
            ):

                if (
                    len(embedding)
                    != EMBEDDING_DIMENSION
                ):

                    raise ValueError(
                        "Invalid embedding dimension."
                    )

                if not all(
                    math.isfinite(value)
                    for value in embedding
                ):

                    raise ValueError(
                        "Embedding contains invalid values."
                    )

                points.append(

                    models.PointStruct(

                        id=point_id,

                        vector=embedding,

                        payload=(
                            desired_points[point_id]
                        ),
                    )
                )

            upsert_knowledge_points(
                points
            )

            inserted_count += len(points)

            print(
                f"Upserted {inserted_count}"
                f"/{len(upsert_ids)} records."
            )

    else:

        print(
            "\nNo new embeddings required."
        )


    # --------------------------------------
    # STEP 9: VERIFY NEW KNOWLEDGE
    # --------------------------------------

    verified_points = (
        get_existing_knowledge_points(
            MANAGED_SOURCES
        )
    )

    verify_desired_points(
        desired_points,
        verified_points,
    )

    print(
        "\nDesired knowledge records verified."
    )


    # --------------------------------------
    # STEP 10: VERIFY SOURCE FILES AGAIN
    # --------------------------------------

    if get_source_hashes() != source_hashes:

        raise RuntimeError(
            "Knowledge files changed during "
            "synchronization. "
            "Stale records were not deleted."
        )


    # --------------------------------------
    # STEP 11: DELETE STALE KNOWLEDGE
    # --------------------------------------

    deleted_count = 0

    if stale_ids:

        print(
            f"\nRemoving {len(stale_ids)} "
            "outdated records..."
        )

        for batch_ids in create_batches(

            sorted(stale_ids),

            SYNC_BATCH_SIZE,
        ):

            delete_knowledge_points(
                batch_ids
            )

            deleted_count += len(
                batch_ids
            )

            print(
                f"Deleted {deleted_count}"
                f"/{len(stale_ids)} stale records."
            )

    else:

        print(
            "\nNo stale records found."
        )


    # --------------------------------------
    # STEP 12: FINAL DATABASE VERIFICATION
    # --------------------------------------

    final_points = (
        get_existing_knowledge_points(
            MANAGED_SOURCES
        )
    )

    final_ids = set(
        final_points.keys()
    )

    if final_ids != desired_ids:

        raise RuntimeError(
            "Final synchronization verification "
            "failed. Run synchronization again."
        )

    verify_desired_points(
        desired_points,
        final_points,
    )


    # --------------------------------------
    # STEP 13: SAVE SYNCHRONIZATION STATE
    # --------------------------------------

    report.update({

        "status": "success",

        "upserted_records": inserted_count,

        "deleted_records": deleted_count,

        "final_records": len(final_ids),

        "embedding_model": EMBEDDING_MODEL,

        "schema_version": (
            KNOWLEDGE_SCHEMA_VERSION
        ),

        "collection_name": (
            QDRANT_COLLECTION_NAME
        ),

        "synchronized_at": datetime.now(
            timezone.utc
        ).isoformat(),
    })

    write_json_atomic(

        SYNC_STATE_PATH,

        report,
    )


    # --------------------------------------
    # STEP 14: DISPLAY FINAL REPORT
    # --------------------------------------

    print("\n" + "=" * 60)

    print("SYNCHRONIZATION COMPLETED")

    print("=" * 60)

    print(
        json.dumps(
            report,
            indent=2,
        )
    )

    return report


# ==========================================
# COMMAND LINE INTERFACE
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(

        description=(
            "Synchronize Ask DK's "
            "professional knowledge."
        )
    )

    parser.add_argument(

        "--dry-run",

        action="store_true",

        help=(
            "Preview synchronization without "
            "modifying Qdrant records."
        ),
    )

    parser.add_argument(

        "--force-parse",

        action="store_true",

        help=(
            "Ignore the cached resume and "
            "parse it again using Groq."
        ),
    )

    args = parser.parse_args()

    synchronize_knowledge(

        dry_run=args.dry_run,

        force_parse=args.force_parse,
    )
