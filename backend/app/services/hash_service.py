
# import hashlib

# from pathlib import Path


# # ------------------------------------------
# # GENERATE HASH FOR TEXT
# # ------------------------------------------

# def generate_text_hash(text: str) -> str:
#     """
#     Generate a SHA-256 hash for a string.
#     """

#     return hashlib.sha256(
#         text.encode("utf-8")
#     ).hexdigest()


# # ------------------------------------------
# # GENERATE HASH FOR FILE
# # ------------------------------------------

# def generate_file_hash(
#     file_path: Path,
# ) -> str:
#     """
#     Generate a SHA-256 hash without loading
#     the complete file into memory.
#     """

#     if not file_path.is_file():

#         raise FileNotFoundError(
#             f"File not found: {file_path}"
#         )

#     hasher = hashlib.sha256()

#     with file_path.open("rb") as file:

#         # Read the file in 64 KB blocks
#         while chunk := file.read(65536):

#             hasher.update(chunk)

#     return hasher.hexdigest()


# # ------------------------------------------
# # TEST
# # ------------------------------------------

# if __name__ == "__main__":

#     from app.core.config import (
#         RESUME_PDF_PATH,
#         PROFILE_JSON_PATH,
#     )

#     print(
#         "Resume hash:",
#         generate_file_hash(
#             RESUME_PDF_PATH
#         ),
#     )

#     print(
#         "Profile hash:",
#         generate_file_hash(
#             PROFILE_JSON_PATH
#         ),
#     )



import hashlib

from pathlib import Path


# ==========================================
# GENERATE TEXT HASH
# ==========================================

def generate_text_hash(text: str) -> str:
    """
    Generate a SHA-256 hash for a string.
    """

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# ==========================================
# GENERATE FILE HASH
# ==========================================

def generate_file_hash(
    file_path: Path,
) -> str:
    """
    Generate a SHA-256 hash for a file.

    Reads the file in blocks to avoid
    loading the entire file into memory.
    """

    if not file_path.is_file():

        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    hasher = hashlib.sha256()

    with file_path.open("rb") as file:

        while chunk := file.read(65536):

            hasher.update(chunk)

    return hasher.hexdigest()


# ==========================================
# TEST HASH SERVICE
# ==========================================

if __name__ == "__main__":

    from app.core.config import (
        RESUME_PDF_PATH,
        PROFILE_JSON_PATH,
    )

    print("\nASK DK - FILE HASHES\n")

    print(
        "Resume hash:",
        generate_file_hash(RESUME_PDF_PATH),
    )

    print(
        "Profile hash:",
        generate_file_hash(PROFILE_JSON_PATH),
    )
