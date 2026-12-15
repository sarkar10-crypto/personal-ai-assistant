


# from typing import Literal

# from pydantic import BaseModel, Field


# # NEW: Represents a previous conversation message
# class ChatHistoryMessage(BaseModel):

#     # Only user and assistant roles are permitted.
#     # Visitors cannot submit system messages.
#     role: Literal["user", "assistant"]

#     content: str = Field(
#         ...,
#         min_length=1,
#         max_length=12000,
#     )


# # UPDATED: Accepts question and conversation history
# class ChatRequest(BaseModel):

#     question: str = Field(
#         ...,
#         min_length=1,
#         max_length=2000,
#         description="Question about Dayal's professional background",
#     )

#     # Previous messages from the active conversation
#     history: list[ChatHistoryMessage] = Field(
#         default_factory=list,
#         max_length=12,
#     )


# class ChatResponse(BaseModel):

#     answer: str


# class HealthResponse(BaseModel):

#     status: str

#     message: str







from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.core.config import (
    MAX_QUESTION_LENGTH,
    MAX_HISTORY_MESSAGES,
    MAX_HISTORY_MESSAGE_LENGTH,
    MAX_HISTORY_TOTAL_LENGTH,
)

from app.core.security import (
    normalize_user_text,
)


# ==========================================
# CONVERSATION HISTORY MESSAGE
# ==========================================

class ChatHistoryMessage(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    role: Literal[
        "user",
        "assistant",
    ]

    # Preserve compatibility with the
    # existing terminal chat implementation.
    content: str = Field(

        ...,

        min_length=1,

        max_length=12000,
    )


    @field_validator("content")
    @classmethod
    def validate_content(
        cls,
        value: str,
    ) -> str:

        return normalize_user_text(value)


# ==========================================
# CHAT REQUEST
# ==========================================

class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    question: str = Field(

        ...,

        min_length=1,

        max_length=MAX_QUESTION_LENGTH,
    )

    history: list[ChatHistoryMessage] = Field(

        default_factory=list,

        max_length=MAX_HISTORY_MESSAGES,
    )


    # --------------------------------------
    # VALIDATE QUESTION
    # --------------------------------------

    @field_validator("question")
    @classmethod
    def validate_question(
        cls,
        value: str,
    ) -> str:

        return normalize_user_text(value)


    # --------------------------------------
    # VALIDATE CONVERSATION HISTORY
    # --------------------------------------

    @field_validator("history")
    @classmethod
    def validate_history(
        cls,
        history: list[ChatHistoryMessage],
    ) -> list[ChatHistoryMessage]:

        total_length = 0

        for message in history:

            if (
                len(message.content)
                > MAX_HISTORY_MESSAGE_LENGTH
            ):

                raise ValueError(
                    "A history message is too long."
                )

            total_length += len(
                message.content
            )

        if (
            total_length
            > MAX_HISTORY_TOTAL_LENGTH
        ):

            raise ValueError(
                "Conversation history is too large."
            )

        return history


# ==========================================
# CHAT RESPONSE
# ==========================================

class ChatResponse(BaseModel):

    answer: str


# ==========================================
# HEALTH RESPONSE
# ==========================================

class HealthResponse(BaseModel):

    status: str

    message: str
