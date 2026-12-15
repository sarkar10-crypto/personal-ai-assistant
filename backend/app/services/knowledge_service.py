# import json
# import os
# import tempfile

# from pathlib import Path
# from uuid import uuid5, NAMESPACE_URL

# from qdrant_client import models

# from app.core.config import (
#     RESUME_PDF_PATH,
#     PROFILE_JSON_PATH,
#     QDRANT_COLLECTION_NAME,
#     RESUME_CACHE_PATH,
#     RESUME_CACHE_VERSION,
#     GROQ_MODEL,
# )
# from app.services.hash_service import (
#     generate_file_hash,
# )

# from app.services.pdf_service import read_pdf
# from app.services.resume_parser import parse_resume
# from app.services.embedding_service import generate_embeddings
# from app.services.vector_service import client, ensure_collection


# # Create a structured knowledge chunk
# def create_chunk(text, category, source):

#     return {
#         "text": text,
#         "category": category,
#         "source": source
#     }


# # Extract professional knowledge from resume
# def load_resume_knowledge():

#     # Step 1: Extract text from PDF
#     resume_text = read_pdf(RESUME_PDF_PATH)

#     # Step 2: Convert resume text into structured data
#     resume = parse_resume(resume_text)

#     chunks = []

#     # Basic professional information
#     chunks.append(
#         create_chunk(
#             f"Professional name: {resume.name}",
#             "professional_profile",
#             "resume"
#         )
#     )

#     # Technical skills
#     if resume.skills:
#         chunks.append(
#             create_chunk(
#                 f"{resume.name}'s technical skills: "
#                 + ", ".join(resume.skills),
#                 "skills",
#                 "resume"
#             )
#         )

#     # Work experience
#     for experience in resume.experiences:

#         text = (
#             f"Name: {resume.name}\n"
#             f"Company: {experience.company}\n"
#             f"Role: {experience.role}\n"
#             f"Duration: {experience.duration}\n"
#             f"Description: {experience.description}\n"
#             f"Skills: {', '.join(experience.skills_used)}"
#         )

#         chunks.append(
#             create_chunk(text, "experience", "resume")
#         )

#     # Projects
#     for project in resume.projects:

#         chunks.append(
#             create_chunk(
#                 f"{resume.name}'s project: {project}",
#                 "projects",
#                 "resume"
#             )
#         )

#     # Education
#     for education in resume.education:

#         text = (
#             f"Name: {resume.name}\n"
#             f"Degree: {education.degree}\n"
#             f"Institution: {education.institution}\n"
#             f"Start year: {education.start_year}\n"
#             f"End year: {education.end_year}"
#         )

#         chunks.append(
#             create_chunk(text, "education", "resume")
#         )

#     # Certifications
#     for certification in resume.certifications:

#         chunks.append(
#             create_chunk(
#                 certification,
#                 "certifications",
#                 "resume"
#             )
#         )

#     return chunks


# # ------------------------------------------
# # NEW: VALIDATE KNOWLEDGE CHUNKS
# # ------------------------------------------

# def validate_chunks(
#     chunks: list[dict],
#     expected_source: str,
# ) -> list[dict]:

#     if not isinstance(chunks, list):
#         raise ValueError(
#             "Knowledge chunks must be a list."
#         )

#     # Safety: do not treat failed extraction
#     # as an intentionally empty knowledge source.
#     if not chunks:

#         raise ValueError(
#             f"No knowledge extracted from "
#             f"{expected_source}."
#         )

#     validated = []

#     for chunk in chunks:

#         if not isinstance(chunk, dict):
#             raise ValueError(
#                 "Invalid knowledge chunk."
#             )

#         text = chunk.get("text")
#         category = chunk.get("category")
#         source = chunk.get("source")

#         if (
#             not isinstance(text, str)
#             or not text.strip()
#         ):
#             raise ValueError(
#                 "Knowledge text cannot be empty."
#             )

#         if (
#             not isinstance(category, str)
#             or not category.strip()
#         ):
#             raise ValueError(
#                 "Knowledge category is missing."
#             )

#         if source != expected_source:

#             raise ValueError(
#                 f"Unexpected knowledge source: "
#                 f"{source}"
#             )

#         validated.append({
#             **chunk,
#             "text": text.strip(),
#             "category": category.strip(),
#             "source": source,
#         })

#     return validated


# # ------------------------------------------
# # NEW: ATOMIC JSON FILE WRITING
# # ------------------------------------------

# def write_json_atomic(
#     file_path: Path,
#     data: dict,
# ) -> None:

#     file_path.parent.mkdir(
#         parents=True,
#         exist_ok=True,
#     )

#     temporary_path = None

#     try:

#         with tempfile.NamedTemporaryFile(
#             mode="w",
#             encoding="utf-8",
#             dir=file_path.parent,
#             delete=False,
#             suffix=".tmp",
#         ) as temporary_file:

#             temporary_path = Path(
#                 temporary_file.name
#             )

#             json.dump(
#                 data,
#                 temporary_file,
#                 indent=2,
#                 ensure_ascii=False,
#             )

#         # Replace only after successful writing
#         os.replace(
#             temporary_path,
#             file_path,
#         )

#     finally:

#         if (
#             temporary_path is not None
#             and temporary_path.exists()
#         ):

#             temporary_path.unlink()


# # ------------------------------------------
# # NEW: CACHED RESUME KNOWLEDGE
# # ------------------------------------------

# def load_cached_resume_knowledge(
#     force_parse: bool = False,
#     write_cache: bool = True,
# ) -> list[dict]:

#     current_hash = generate_file_hash(
#         RESUME_PDF_PATH
#     )

#     if (
#         not force_parse
#         and RESUME_CACHE_PATH.exists()
#     ):

#         try:

#             cached_data = json.loads(
#                 RESUME_CACHE_PATH.read_text(
#                     encoding="utf-8"
#                 )
#             )

#             if (
#                 cached_data.get("file_hash")
#                 == current_hash

#                 and cached_data.get("version")
#                 == RESUME_CACHE_VERSION

#                 and cached_data.get("model")
#                 == GROQ_MODEL
#             ):

#                 chunks = validate_chunks(
#                     cached_data.get("chunks", []),
#                     "resume",
#                 )

#                 print(
#                     "Resume unchanged. "
#                     "Using cached knowledge."
#                 )

#                 return chunks

#         except (
#             OSError,
#             ValueError,
#             TypeError,
#             AttributeError,
#         ):

#             print(
#                 "Resume cache invalid. "
#                 "Rebuilding knowledge."
#             )

#     print(
#         "Parsing resume using Groq..."
#     )

#     # Reuse existing resume extraction logic
#     chunks = validate_chunks(
#         load_resume_knowledge(),
#         "resume",
#     )

#     # Ensure the file was not edited
#     # while parsing was in progress.
#     if generate_file_hash(
#         RESUME_PDF_PATH
#     ) != current_hash:

#         raise RuntimeError(
#             "Resume changed during parsing. "
#             "Run synchronization again."
#         )

#     if write_cache:

#         cache_data = {
#             "version": RESUME_CACHE_VERSION,
#             "model": GROQ_MODEL,
#             "file_hash": current_hash,
#             "chunks": chunks,
#         }

#         write_json_atomic(
#             RESUME_CACHE_PATH,
#             cache_data,
#         )

#         print("Resume knowledge cached.")

#     return chunks


# # ------------------------------------------
# # NEW: PREPARE ALL KNOWLEDGE
# # ------------------------------------------

# def load_all_knowledge(
#     force_parse: bool = False,
#     write_cache: bool = True,
# ) -> list[dict]:

#     if not PROFILE_JSON_PATH.is_file():

#         raise FileNotFoundError(
#             "profile.json was not found."
#         )

#     if not PROFILE_JSON_PATH.read_text(
#         encoding="utf-8"
#     ).strip():

#         raise ValueError(
#             "profile.json cannot be empty."
#         )

#     resume_chunks = (
#         load_cached_resume_knowledge(
#             force_parse=force_parse,
#             write_cache=write_cache,
#         )
#     )

#     profile_chunks = validate_chunks(
#         load_profile_knowledge(),
#         "profile",
#     )

#     print(
#         f"Resume chunks: {len(resume_chunks)}"
#     )

#     print(
#         f"Profile chunks: {len(profile_chunks)}"
#     )

#     return resume_chunks + profile_chunks


# # Load additional professional information
# def load_profile_knowledge():

#     if not PROFILE_JSON_PATH.exists():
#         return []

#     with open(PROFILE_JSON_PATH, "r", encoding="utf-8") as file:
#         content = file.read().strip()

#     if not content:
#         return []

#     profile = json.loads(content)

#     chunks = []

#     # Only approved professional categories
#     allowed_categories = [
#         "professional_summary",
#         "skills",
#         "experience",
#         "projects",
#         "technical_architecture",
#         "achievements",
#         "certifications"
#     ]

#     for category in allowed_categories:

#         information = profile.get(category)

#         if not information:
#             continue

#         items = (
#             information
#             if isinstance(information, list)
#             else [information]
#         )

#         for item in items:

#             text = (
#                 item
#                 if isinstance(item, str)
#                 else json.dumps(item, ensure_ascii=False)
#             )

#             chunks.append(
#                 create_chunk(text, category, "profile")
#             )

#     return chunks


# # Generate a deterministic point ID
# def generate_point_id(chunk):

#     unique_text = (
#         f"{chunk['source']}:"
#         f"{chunk['category']}:"
#         f"{chunk['text']}"
#     )

#     return str(uuid5(NAMESPACE_URL, unique_text))


# # Main knowledge ingestion function
# def ingest_knowledge():

#     print("Loading resume knowledge...")

#     resume_chunks = load_resume_knowledge()

#     print("Loading profile knowledge...")

#     profile_chunks = load_profile_knowledge()

#     # Combine both knowledge sources
#     chunks = resume_chunks + profile_chunks

#     if not chunks:
#         raise ValueError("No professional knowledge found.")

#     print(f"Total knowledge chunks: {len(chunks)}")

#     # Extract text from each chunk
#     texts = [chunk["text"] for chunk in chunks]

#     print("Generating embeddings...")

#     embeddings = generate_embeddings(texts)

#     # Ensure Qdrant collection exists
#     ensure_collection()

#     points = []

#     for chunk, embedding in zip(chunks, embeddings):

#         point = models.PointStruct(
#             id=generate_point_id(chunk),
#             vector=embedding,
#             payload=chunk
#         )

#         points.append(point)

#     print("Storing knowledge in Qdrant...")

#     client.upsert(
#         collection_name=QDRANT_COLLECTION_NAME,
#         points=points,
#         wait=True
#     )

#     print("Knowledge ingestion completed successfully.")

#     return {
#         "resume_chunks": len(resume_chunks),
#         "profile_chunks": len(profile_chunks),
#         "total_chunks": len(chunks)
#     }




import json
import os
import tempfile

from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from app.core.config import (
    RESUME_PDF_PATH,
    PROFILE_JSON_PATH,
    RESUME_CACHE_PATH,
    RESUME_CACHE_VERSION,
    GROQ_MODEL,
)

from app.services.pdf_service import read_pdf

from app.services.resume_parser import parse_resume

from app.services.hash_service import (
    generate_file_hash,
)


# ==========================================
# CREATE KNOWLEDGE CHUNK
# ==========================================

def create_chunk(
    text: str,
    category: str,
    source: str,
) -> dict:
    """
    Create a standardized knowledge chunk.
    """

    return {
        "text": text.strip(),
        "category": category,
        "source": source,
    }


# ==========================================
# LOAD RESUME KNOWLEDGE
# ==========================================

def load_resume_knowledge() -> list[dict]:
    """
    Extract structured professional knowledge
    from the resume PDF using Groq.
    """

    print("Reading resume PDF...")

    resume_text = read_pdf(RESUME_PDF_PATH)

    print("Extracting structured resume data...")

    resume = parse_resume(resume_text)

    chunks = []


    # --------------------------------------
    # PROFESSIONAL IDENTITY
    # --------------------------------------

    if resume.name:

        chunks.append(

            create_chunk(
                text=f"Professional name: {resume.name}",
                category="identity",
                source="resume",
            )
        )


    # --------------------------------------
    # TECHNICAL SKILLS
    # --------------------------------------

    if resume.skills:

        skills = ", ".join(resume.skills)

        chunks.append(

            create_chunk(
                text=f"Technical skills: {skills}",
                category="skills",
                source="resume",
            )
        )


    # --------------------------------------
    # WORK EXPERIENCE
    # --------------------------------------

    for experience in resume.experiences:

        skills_used = ", ".join(
            experience.skills_used
        )

        experience_text = (
            f"Company: {experience.company}\n"
            f"Role: {experience.role}\n"
            f"Duration: {experience.duration}\n"
            f"Description: {experience.description}\n"
            f"Skills used: {skills_used}"
        )

        chunks.append(

            create_chunk(
                text=experience_text,
                category="experience",
                source="resume",
            )
        )


    # --------------------------------------
    # PROJECTS
    # --------------------------------------

    for project in resume.projects:

        if isinstance(project, str):

            project_text = project

        elif hasattr(project, "model_dump"):

            project_text = json.dumps(
                project.model_dump(),
                ensure_ascii=False,
            )

        else:

            project_text = json.dumps(
                project,
                ensure_ascii=False,
            )

        chunks.append(

            create_chunk(
                text=f"Project: {project_text}",
                category="projects",
                source="resume",
            )
        )


    # --------------------------------------
    # EDUCATION
    # --------------------------------------

    for education in resume.education:

        if hasattr(education, "model_dump"):

            education_data = education.model_dump()

            education_text = json.dumps(
                education_data,
                ensure_ascii=False,
            )

        elif isinstance(education, str):

            education_text = education

        else:

            education_text = json.dumps(
                education,
                ensure_ascii=False,
            )

        chunks.append(

            create_chunk(
                text=f"Education: {education_text}",
                category="education",
                source="resume",
            )
        )


    # --------------------------------------
    # CERTIFICATIONS
    # --------------------------------------

    for certification in resume.certifications:

        chunks.append(

            create_chunk(
                text=f"Certification: {certification}",
                category="certifications",
                source="resume",
            )
        )


    # Dedicated email and phone fields are
    # intentionally excluded from embeddings.
    #
    # Approved professional contact information
    # is handled directly by chat_service.py.

    return chunks


# ==========================================
# LOAD PROFILE KNOWLEDGE
# ==========================================

def load_profile_knowledge() -> list[dict]:
    """
    Extract approved professional knowledge
    from profile.json.
    """

    if not PROFILE_JSON_PATH.is_file():

        raise FileNotFoundError(
            f"Profile not found: {PROFILE_JSON_PATH}"
        )

    content = PROFILE_JSON_PATH.read_text(
        encoding="utf-8"
    ).strip()

    if not content:

        raise ValueError(
            "profile.json cannot be empty."
        )

    profile = json.loads(content)

    if not isinstance(profile, dict):

        raise ValueError(
            "profile.json must contain a JSON object."
        )


    # Only approved professional fields
    # are included in the vector database.

    approved_fields = [
        "professional_summary",
        "skills",
        "experience",
        "projects",
        "technical_architecture",
        "achievements",
        "certifications",
    ]

    chunks = []

    for field in approved_fields:

        value = profile.get(field)

        if not value:
            continue

        if isinstance(value, list):

            items = value

        else:

            items = [value]

        for item in items:

            if not item:
                continue

            if isinstance(item, str):

                text = item.strip()

            else:

                text = json.dumps(
                    item,
                    ensure_ascii=False,
                    sort_keys=True,
                )

            if not text:
                continue

            category_label = field.replace(
                "_",
                " ",
            ).title()

            chunks.append(

                create_chunk(
                    text=f"{category_label}: {text}",
                    category=field,
                    source="profile",
                )
            )


    # professional_contact and career_status
    # are deliberately excluded.
    #
    # chat_service.py reads those structured
    # fields directly from profile.json.

    return chunks


# ==========================================
# LEGACY DETERMINISTIC POINT ID
# ==========================================

def generate_point_id(chunk: dict) -> str:
    """
    Retained for compatibility with previous
    ingestion-related code.

    The synchronization engine uses its own
    versioned vector identity.
    """

    identity = (
        f"{chunk['source']}:"
        f"{chunk['category']}:"
        f"{chunk['text']}"
    )

    return str(
        uuid5(
            NAMESPACE_URL,
            identity,
        )
    )


# ==========================================
# NEW: VALIDATE KNOWLEDGE CHUNKS
# ==========================================

def validate_chunks(
    chunks: list[dict],
    expected_source: str,
) -> list[dict]:

    if not isinstance(chunks, list):

        raise ValueError(
            "Knowledge chunks must be a list."
        )

    if not chunks:

        raise ValueError(
            f"No knowledge extracted from "
            f"{expected_source}."
        )

    validated = []

    for chunk in chunks:

        if not isinstance(chunk, dict):

            raise ValueError(
                "Invalid knowledge chunk."
            )

        text = chunk.get("text")

        category = chunk.get("category")

        source = chunk.get("source")

        if (
            not isinstance(text, str)
            or not text.strip()
        ):

            raise ValueError(
                "Knowledge text cannot be empty."
            )

        if (
            not isinstance(category, str)
            or not category.strip()
        ):

            raise ValueError(
                "Knowledge category is missing."
            )

        if source != expected_source:

            raise ValueError(
                f"Unexpected source: {source}"
            )

        validated.append({
            **chunk,
            "text": text.strip(),
            "category": category.strip(),
            "source": source,
        })

    return validated


# ==========================================
# NEW: ATOMIC JSON WRITING
# ==========================================

def write_json_atomic(
    file_path: Path,
    data: dict,
) -> None:
    """
    Write JSON to a temporary file before
    replacing the destination file.
    """

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:

            temporary_path = Path(
                temporary_file.name
            )

            json.dump(
                data,
                temporary_file,
                indent=2,
                ensure_ascii=False,
            )

        os.replace(
            temporary_path,
            file_path,
        )

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):

            temporary_path.unlink()


# ==========================================
# NEW: CACHED RESUME KNOWLEDGE
# ==========================================

def load_cached_resume_knowledge(
    force_parse: bool = False,
    write_cache: bool = True,
) -> list[dict]:
    """
    Reuse cached resume knowledge when the
    PDF and parsing configuration are unchanged.
    """

    current_hash = generate_file_hash(
        RESUME_PDF_PATH
    )


    # --------------------------------------
    # CHECK EXISTING CACHE
    # --------------------------------------

    if (
        not force_parse
        and RESUME_CACHE_PATH.is_file()
    ):

        try:

            cached_data = json.loads(
                RESUME_CACHE_PATH.read_text(
                    encoding="utf-8"
                )
            )

            if (
                cached_data.get("file_hash")
                == current_hash

                and cached_data.get("version")
                == RESUME_CACHE_VERSION

                and cached_data.get("model")
                == GROQ_MODEL
            ):

                chunks = validate_chunks(
                    cached_data.get("chunks", []),
                    "resume",
                )

                print(
                    "Resume unchanged. "
                    "Using cached knowledge."
                )

                return chunks

        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
        ):

            print(
                "Resume cache invalid. "
                "Rebuilding knowledge."
            )


    # --------------------------------------
    # PARSE RESUME AGAIN
    # --------------------------------------

    print("Parsing resume using Groq...")

    chunks = validate_chunks(
        load_resume_knowledge(),
        "resume",
    )


    # Make sure the resume was not changed
    # while parsing was in progress.

    if generate_file_hash(
        RESUME_PDF_PATH
    ) != current_hash:

        raise RuntimeError(
            "Resume changed during parsing. "
            "Run synchronization again."
        )


    # --------------------------------------
    # SAVE CACHE
    # --------------------------------------

    if write_cache:

        cache_data = {
            "version": RESUME_CACHE_VERSION,
            "model": GROQ_MODEL,
            "file_hash": current_hash,
            "chunks": chunks,
        }

        write_json_atomic(
            RESUME_CACHE_PATH,
            cache_data,
        )

        print("Resume knowledge cached.")

    return chunks


# ==========================================
# NEW: LOAD ALL KNOWLEDGE
# ==========================================

def load_all_knowledge(
    force_parse: bool = False,
    write_cache: bool = True,
) -> list[dict]:
    """
    Prepare and validate all knowledge before
    making changes to Qdrant.
    """

    # Validate profile first to avoid unnecessary
    # Groq calls when profile.json is invalid.

    profile_chunks = validate_chunks(
        load_profile_knowledge(),
        "profile",
    )

    resume_chunks = load_cached_resume_knowledge(
        force_parse=force_parse,
        write_cache=write_cache,
    )

    all_chunks = resume_chunks + profile_chunks

    print(f"Resume chunks: {len(resume_chunks)}")

    print(f"Profile chunks: {len(profile_chunks)}")

    print(f"Total chunks: {len(all_chunks)}")

    return all_chunks


# ==========================================
# UPDATED: KNOWLEDGE INGESTION
# ==========================================

def ingest_knowledge():
    """
    Redirect the previous ingestion command
    to the new synchronization engine.
    """

    # Local import avoids circular imports.

    from app.services.sync_service import (
        synchronize_knowledge,
    )

    return synchronize_knowledge()


# ==========================================
# TERMINAL EXECUTION
# ==========================================

if __name__ == "__main__":

    ingest_knowledge()
