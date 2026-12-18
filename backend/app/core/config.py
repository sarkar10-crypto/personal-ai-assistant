
# # import os
# # from pathlib import Path

# # from dotenv import load_dotenv


# # # Locate the backend directory
# # BASE_DIR = Path(__file__).resolve().parents[2]

# # # Load environment variables from backend/.env
# # ENV_FILE = BASE_DIR / ".env"
# # load_dotenv(ENV_FILE)


# # def get_required_env(name: str) -> str:
# #     """
# #     Get a required environment variable.
# #     Raise an error if it is missing.
# #     """
# #     value = os.getenv(name)

# #     if not value:
# #         raise ValueError(f"Missing required environment variable: {name}")

# #     return value


# # # Groq configuration
# # GROQ_API_KEY = get_required_env("GROQ_API_KEY")
# # GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


# # # Qdrant configuration
# # QDRANT_URL = get_required_env("QDRANT_URL")
# # QDRANT_API_KEY = get_required_env("QDRANT_API_KEY")

# # QDRANT_COLLECTION_NAME = os.getenv(
# #     "QDRANT_COLLECTION_NAME",
# #     "dayal_professional_knowledge"
# # )


# # # Embedding configuration
# # EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
# # EMBEDDING_DIMENSION = 384


# # # Knowledge files
# # KNOWLEDGE_DIR = BASE_DIR / "app" / "knowledge"

# # RESUME_PDF_PATH = KNOWLEDGE_DIR / "dayalkumarsarkar_resume.pdf"
# # PROFILE_JSON_PATH = KNOWLEDGE_DIR / "profile.json"

# # # ------------------------------------------
# # # KNOWLEDGE SYNCHRONIZATION CONFIGURATION
# # # ------------------------------------------

# # CACHE_DIR = BASE_DIR / ".cache"

# # RESUME_CACHE_PATH = (
# #     CACHE_DIR / "resume_knowledge.json"
# # )

# # SYNC_STATE_PATH = (
# #     CACHE_DIR / "knowledge_sync_state.json"
# # )

# # # Increment when resume parsing or
# # # resume chunking logic changes.
# # RESUME_CACHE_VERSION = 1

# # # Increment when knowledge chunking or
# # # vector identity logic changes.
# # KNOWLEDGE_SCHEMA_VERSION = 1

# # SYNC_BATCH_SIZE = 32






# import os

# from pathlib import Path
# from dotenv import load_dotenv


# # ==========================================
# # BASE DIRECTORY
# # ==========================================

# BASE_DIR = Path(__file__).resolve().parents[2]

# load_dotenv(BASE_DIR / ".env")


# # ==========================================
# # GROQ CONFIGURATION
# # ==========================================

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# GROQ_MODEL = os.getenv(
#     "GROQ_MODEL",
#     "openai/gpt-oss-120b",
# )


# # ==========================================
# # QDRANT CONFIGURATION
# # ==========================================

# QDRANT_URL = os.getenv("QDRANT_URL")

# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# QDRANT_COLLECTION_NAME = os.getenv(
#     "QDRANT_COLLECTION_NAME",
#     "dayal_professional_knowledge",
# )


# # ==========================================
# # EMBEDDING CONFIGURATION
# # ==========================================

# EMBEDDING_MODEL = os.getenv(
#     "EMBEDDING_MODEL",
#     "sentence-transformers/all-MiniLM-L6-v2",
# )

# EMBEDDING_DIMENSION = int(
#     os.getenv("EMBEDDING_DIMENSION", "384")
# )


# # ==========================================
# # KNOWLEDGE FILE PATHS
# # ==========================================

# KNOWLEDGE_DIR = BASE_DIR / "app" / "knowledge"

# RESUME_PDF_PATH = (
#     KNOWLEDGE_DIR / "dayalkumarsarkar_resume.pdf"
# )

# PROFILE_JSON_PATH = (
#     KNOWLEDGE_DIR / "profile.json"
# )


# # ==========================================
# # NEW: KNOWLEDGE CACHE CONFIGURATION
# # ==========================================

# CACHE_DIR = BASE_DIR / ".cache"

# RESUME_CACHE_PATH = (
#     CACHE_DIR / "resume_knowledge.json"
# )

# SYNC_STATE_PATH = (
#     CACHE_DIR / "knowledge_sync_state.json"
# )


# # ==========================================
# # NEW: VERSION MANAGEMENT
# # ==========================================

# # Increase when resume parsing or resume
# # chunking logic changes.
# RESUME_CACHE_VERSION = 1

# # Increase when knowledge schema or
# # embedding generation logic changes.
# KNOWLEDGE_SCHEMA_VERSION = 1


# # ==========================================
# # NEW: SYNCHRONIZATION CONFIGURATION
# # ==========================================

# SYNC_BATCH_SIZE = 32


# # ==========================================
# # VALIDATE ENVIRONMENT VARIABLES
# # ==========================================

# required_variables = {
#     "GROQ_API_KEY": GROQ_API_KEY,
#     "QDRANT_URL": QDRANT_URL,
#     "QDRANT_API_KEY": QDRANT_API_KEY,
# }

# for variable_name, value in required_variables.items():

#     if not value:

#         raise ValueError(
#             f"{variable_name} is missing "
#             "from the .env file."
#         )

# if EMBEDDING_DIMENSION <= 0:

#     raise ValueError(
#         "EMBEDDING_DIMENSION must be positive."
#     )








import os

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# BASE DIRECTORY
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ==========================================
# GROQ CONFIGURATION
# ==========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b",
)


# ==========================================
# QDRANT CONFIGURATION
# ==========================================

QDRANT_URL = os.getenv("QDRANT_URL")

QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

QDRANT_COLLECTION_NAME = os.getenv(
    "QDRANT_COLLECTION_NAME",
    "dayal_professional_knowledge",
)


# ==========================================
# EMBEDDING CONFIGURATION
# ==========================================

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)

EMBEDDING_DIMENSION = int(
    os.getenv("EMBEDDING_DIMENSION", "384")
)


# ==========================================
# KNOWLEDGE PATHS
# ==========================================

KNOWLEDGE_DIR = BASE_DIR / "app" / "knowledge"

RESUME_PDF_PATH = (
    KNOWLEDGE_DIR / "dayalkumarsarkar_resume.pdf"
)

PROFILE_JSON_PATH = (
    KNOWLEDGE_DIR / "profile.json"
)


# ==========================================
# KNOWLEDGE SYNCHRONIZATION
# ==========================================

CACHE_DIR = BASE_DIR / ".cache"

RESUME_CACHE_PATH = (
    CACHE_DIR / "resume_knowledge.json"
)

SYNC_STATE_PATH = (
    CACHE_DIR / "knowledge_sync_state.json"
)

RESUME_CACHE_VERSION = 1

KNOWLEDGE_SCHEMA_VERSION = 2

SYNC_BATCH_SIZE = 32


# ==========================================
# NEW: APPLICATION ENVIRONMENT
# ==========================================

APP_ENV = os.getenv(
    "APP_ENV",
    "development",
).strip().lower()

IS_PRODUCTION = APP_ENV == "production"


# ==========================================
# NEW: CORS CONFIGURATION
# ==========================================

ALLOWED_ORIGINS = [

    origin.strip().rstrip("/")

    for origin in os.getenv(

        "ALLOWED_ORIGINS",

        "" if IS_PRODUCTION else (
            "http://localhost:3000,"
            "http://127.0.0.1:3000"
        ),

    ).split(",")

    if origin.strip()
]


# ==========================================
# NEW: RATE LIMITING
# ==========================================

RATE_LIMIT_PER_MINUTE = int(
    os.getenv("RATE_LIMIT_PER_MINUTE", "10")
)

RATE_LIMIT_PER_DAY = int(
    os.getenv("RATE_LIMIT_PER_DAY", "100")
)

GLOBAL_RATE_LIMIT_PER_DAY = int(
    os.getenv("GLOBAL_RATE_LIMIT_PER_DAY", "500")
)


# ==========================================
# NEW: CONCURRENCY LIMITS
# ==========================================

MAX_CONCURRENT_REQUESTS = int(
    os.getenv("MAX_CONCURRENT_REQUESTS", "3")
)

MAX_CONCURRENT_PER_CLIENT = int(
    os.getenv("MAX_CONCURRENT_PER_CLIENT", "1")
)


# ==========================================
# NEW: REQUEST VALIDATION LIMITS
# ==========================================

MAX_REQUEST_BODY_BYTES = int(
    os.getenv("MAX_REQUEST_BODY_BYTES", "131072")
)

MAX_QUESTION_LENGTH = 2000

MAX_HISTORY_MESSAGES = 12

MAX_HISTORY_MESSAGE_LENGTH = 4000

MAX_HISTORY_TOTAL_LENGTH = 12000


# ==========================================
# NEW: LOGGING
# ==========================================

LOG_LEVEL = os.getenv(
    "LOG_LEVEL",
    "INFO",
).upper()


# ==========================================
# VALIDATE REQUIRED CONFIGURATION
# ==========================================

required_variables = {

    "GROQ_API_KEY": GROQ_API_KEY,

    "QDRANT_URL": QDRANT_URL,

    "QDRANT_API_KEY": QDRANT_API_KEY,
}

for variable_name, value in required_variables.items():

    if not value:

        raise ValueError(
            f"{variable_name} is missing."
        )


positive_settings = {

    "EMBEDDING_DIMENSION": EMBEDDING_DIMENSION,

    "RATE_LIMIT_PER_MINUTE": RATE_LIMIT_PER_MINUTE,

    "RATE_LIMIT_PER_DAY": RATE_LIMIT_PER_DAY,

    "GLOBAL_RATE_LIMIT_PER_DAY": (
        GLOBAL_RATE_LIMIT_PER_DAY
    ),

    "MAX_CONCURRENT_REQUESTS": (
        MAX_CONCURRENT_REQUESTS
    ),

    "MAX_CONCURRENT_PER_CLIENT": (
        MAX_CONCURRENT_PER_CLIENT
    ),

    "MAX_REQUEST_BODY_BYTES": (
        MAX_REQUEST_BODY_BYTES
    ),
}

for setting, value in positive_settings.items():

    if value <= 0:

        raise ValueError(
            f"{setting} must be positive."
        )


if APP_ENV not in {"development", "production"}:

    raise ValueError(
        "APP_ENV must be development or production."
    )


if IS_PRODUCTION:

    if not ALLOWED_ORIGINS:

        raise ValueError(
            "Production requires ALLOWED_ORIGINS."
        )

    if any(
        not origin.startswith("https://")
        or "*" in origin
        for origin in ALLOWED_ORIGINS
    ):

        raise ValueError(
            "Production origins must use HTTPS "
            "and cannot contain wildcards."
        )
