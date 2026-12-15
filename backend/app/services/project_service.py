import json

from app.core.config import PROFILE_JSON_PATH


# Supported project categories
VALID_PROJECT_TYPES = {
    "professional",
    "personal",
    "internship",
}


def load_projects() -> list[dict]:
    """
    Load registered projects directly from profile.json.

    The project catalog is our authoritative source
    for project names, categories and exact counts.
    """

    # Check whether profile.json exists
    if not PROFILE_JSON_PATH.exists():
        raise FileNotFoundError(
            f"Profile file not found: {PROFILE_JSON_PATH}"
        )

    # Read the JSON file
    content = PROFILE_JSON_PATH.read_text(
        encoding="utf-8"
    ).strip()

    # Validate that the file is not empty
    if not content:
        raise ValueError("profile.json is empty.")

    # Convert JSON text into a Python dictionary
    profile = json.loads(content)

    if not isinstance(profile, dict):
        raise ValueError(
            "profile.json must contain a JSON object."
        )

    # Extract the projects array
    projects = profile.get("projects")

    # Validate the projects array
    if not isinstance(projects, list):
        raise ValueError(
            "The projects field must be a list."
        )

    return projects


def get_unique_projects() -> list[dict]:
    """
    Deduplicate projects using their unique IDs.

    Repeated IDs are counted only once.
    Conflicting entries are rejected instead of
    silently choosing incorrect information.
    """

    projects = load_projects()

    # Dictionary used for deduplication
    unique_projects = {}

    for project in projects:

        # Every project must be a dictionary
        if not isinstance(project, dict):
            raise ValueError(
                "Every project must be a JSON object."
            )

        project_id = project.get("id")
        project_name = project.get("name")
        project_type = project.get("type")

        # Validate project ID
        if (
            not isinstance(project_id, str)
            or not project_id.strip()
        ):
            raise ValueError(
                "Every project must have a valid ID."
            )

        # Normalize project ID
        project_id = project_id.strip().lower()

        # Validate project name
        if (
            not isinstance(project_name, str)
            or not project_name.strip()
        ):
            raise ValueError(
                f"Project '{project_id}' has no valid name."
            )

        # Validate project type
        if (
            not isinstance(project_type, str)
            or project_type not in VALID_PROJECT_TYPES
        ):
            raise ValueError(
                f"Invalid project type for '{project_id}'."
            )

        # Create a normalized project object
        normalized_project = {
            **project,
            "id": project_id,
            "name": project_name.strip(),
        }

        # Check whether this project already exists
        if project_id in unique_projects:

            existing_project = unique_projects[project_id]

            # Reject conflicting duplicate records
            if existing_project != normalized_project:
                raise ValueError(
                    f"Conflicting duplicate project: "
                    f"{project_id}"
                )

            # Skip an identical duplicate
            continue

        # Store the project using its unique ID
        unique_projects[project_id] = normalized_project

    # Convert dictionary values back into a list
    return list(unique_projects.values())


def get_project_summary() -> dict:
    """
    Calculate project statistics programmatically.

    The LLM does not calculate these numbers.
    """

    projects = get_unique_projects()

    # Filter professional projects
    professional_projects = [
        project
        for project in projects
        if project["type"] == "professional"
    ]

    # Filter personal projects
    personal_projects = [
        project
        for project in projects
        if project["type"] == "personal"
    ]

    # Filter internship projects
    internship_projects = [
        project
        for project in projects
        if project["type"] == "internship"
    ]

    # Return verified catalog statistics
    return {
        "total_registered_projects": len(projects),

        "professional_project_count": len(
            professional_projects
        ),

        "personal_project_count": len(
            personal_projects
        ),

        "internship_project_count": len(
            internship_projects
        ),

        "project_names": [
            project["name"]
            for project in projects
        ],

        "professional_projects": [
            project["name"]
            for project in professional_projects
        ],

        "personal_projects": [
            project["name"]
            for project in personal_projects
        ],

        "internship_projects": [
            project["name"]
            for project in internship_projects
        ],
    }


def get_project_context() -> dict:
    """
    Return both the project catalog and verified
    project statistics for the LLM.
    """

    return {
        "scope": (
            "These counts represent explicitly registered "
            "projects, not necessarily every project Dayal "
            "has ever completed."
        ),
        "summary": get_project_summary(),
        "projects": get_unique_projects(),
    }


# Run this file independently for testing
if __name__ == "__main__":

    print("\nPROJECT SUMMARY\n")

    summary = get_project_summary()

    print(
        json.dumps(
            summary,
            indent=4,
            ensure_ascii=False,
        )
    )