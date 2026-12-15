




# import logging

# from fastapi import FastAPI, HTTPException

# from fastapi.middleware.cors import CORSMiddleware

# from app.schemas.chat import (
#     ChatRequest,
#     ChatResponse,
#     HealthResponse,
# )

# from app.services.chat_service import (
#     ask_question,
# )


# logging.basicConfig(
#     level=logging.INFO
# )

# logger = logging.getLogger(__name__)


# app = FastAPI(
#     title="Ask DK",

#     description=(
#         "A conversational RAG-based "
#         "professional AI assistant."
#     ),

#     version="2.0.0",
# )


# # ------------------------------------------
# # CORS CONFIGURATION
# # ------------------------------------------

# app.add_middleware(
#     CORSMiddleware,

#     allow_origins=[
#         "http://localhost:3000",
#         "http://127.0.0.1:3000",
#     ],

#     allow_credentials=False,

#     allow_methods=[
#         "GET",
#         "POST",
#     ],

#     allow_headers=[
#         "Content-Type",
#     ],
# )


# # ------------------------------------------
# # ROOT ENDPOINT
# # ------------------------------------------

# @app.get("/")
# def root():

#     return {
#         "message": "Welcome to Ask DK"
#     }


# # ------------------------------------------
# # HEALTH CHECK
# # ------------------------------------------

# @app.get(
#     "/api/health",
#     response_model=HealthResponse,
# )
# def health_check():

#     return HealthResponse(
#         status="healthy",
#         message="Ask DK API is running",
#     )


# # ------------------------------------------
# # CHAT ENDPOINT
# # ------------------------------------------

# @app.post(
#     "/api/chat",
#     response_model=ChatResponse,
# )
# def chat(
#     request: ChatRequest,
# ):

#     question = request.question.strip()

#     if not question:

#         raise HTTPException(
#             status_code=400,
#             detail="Question cannot be empty.",
#         )

#     try:

#         # UPDATED: Forward conversation history
#         # along with the latest question.

#         answer = ask_question(
#             question=question,
#             history=request.history,
#         )

#         return ChatResponse(
#             answer=answer,
#         )

#     except Exception:

#         logger.exception(
#             "Failed to generate AI response"
#         )

#         raise HTTPException(
#             status_code=500,
#             detail=(
#                 "Unable to generate a response. "
#                 "Please try again."
#             ),
#         )



# import json
# import logging

# from collections.abc import Iterator

# from fastapi import FastAPI, HTTPException

# from fastapi.middleware.cors import CORSMiddleware

# from fastapi.responses import StreamingResponse

# from app.schemas.chat import (
#     ChatRequest,
#     ChatResponse,
#     HealthResponse,
# )

# from app.services.chat_service import (
#     ask_question,
#     stream_question,
# )


# logging.basicConfig(
#     level=logging.INFO
# )

# logger = logging.getLogger(__name__)


# app = FastAPI(
#     title="Ask DK",

#     description=(
#         "A conversational RAG-based professional "
#         "AI assistant with streaming responses."
#     ),

#     version="3.0.0",
# )


# # ------------------------------------------
# # CORS CONFIGURATION
# # ------------------------------------------

# app.add_middleware(
#     CORSMiddleware,

#     allow_origins=[
#         "http://localhost:3000",
#         "http://127.0.0.1:3000",
#     ],

#     allow_credentials=False,

#     allow_methods=[
#         "GET",
#         "POST",
#     ],

#     allow_headers=[
#         "Content-Type",
#     ],
# )


# # ------------------------------------------
# # ROOT ENDPOINT
# # ------------------------------------------

# @app.get("/")
# def root():

#     return {
#         "message": "Welcome to Ask DK"
#     }


# # ------------------------------------------
# # HEALTH CHECK
# # ------------------------------------------

# @app.get(
#     "/api/health",
#     response_model=HealthResponse,
# )
# def health_check():

#     return HealthResponse(
#         status="healthy",
#         message="Ask DK API is running",
#     )


# # ------------------------------------------
# # EXISTING: NORMAL CHAT ENDPOINT
# # ------------------------------------------

# @app.post(
#     "/api/chat",
#     response_model=ChatResponse,
# )
# def chat(
#     request: ChatRequest,
# ):

#     question = request.question.strip()

#     if not question:

#         raise HTTPException(
#             status_code=400,
#             detail="Question cannot be empty.",
#         )

#     try:

#         answer = ask_question(
#             question=question,
#             history=request.history,
#         )

#         return ChatResponse(
#             answer=answer,
#         )

#     except Exception:

#         logger.exception(
#             "Failed to generate AI response"
#         )

#         raise HTTPException(
#             status_code=500,
#             detail=(
#                 "Unable to generate a response. "
#                 "Please try again."
#             ),
#         )


# # ------------------------------------------
# # NEW: SSE EVENT FORMATTER
# # ------------------------------------------

# def format_sse_event(
#     event_type: str,
#     **data,
# ) -> str:
#     """
#     Convert Python data into an SSE event.

#     Every SSE event ends with two newline characters.
#     """

#     payload = {
#         "type": event_type,
#         **data,
#     }

#     serialized_data = json.dumps(
#         payload,
#         ensure_ascii=False,
#     )

#     return f"data: {serialized_data}\n\n"


# # ------------------------------------------
# # NEW: STREAMING EVENT GENERATOR
# # ------------------------------------------

# def generate_stream_events(
#     request: ChatRequest,
# ) -> Iterator[str]:
#     """
#     Forward Groq text chunks as SSE events.
#     """

#     answer_stream = None

#     try:

#         # Notify frontend that processing started
#         yield format_sse_event(
#             "start"
#         )

#         answer_stream = stream_question(
#             question=request.question.strip(),
#             history=request.history,
#         )

#         # Send every generated text chunk
#         for chunk in answer_stream:

#             yield format_sse_event(
#                 "delta",
#                 content=chunk,
#             )

#         # Notify frontend that generation finished
#         yield format_sse_event(
#             "done"
#         )

#     except Exception:

#         logger.exception(
#             "Streaming response failed"
#         )

#         # Once streaming starts, we cannot replace
#         # the HTTP response with a normal JSON error.
#         # Instead, send an SSE error event.

#         yield format_sse_event(
#             "error",
#             message=(
#                 "Response generation was interrupted. "
#                 "Please try again."
#             ),
#         )

#     finally:

#         # Attempt to release the upstream generator
#         if answer_stream is not None:
#             answer_stream.close()


# # ------------------------------------------
# # NEW: STREAMING CHAT ENDPOINT
# # ------------------------------------------

# @app.post("/api/chat/stream")
# def chat_stream(
#     request: ChatRequest,
# ):

#     question = request.question.strip()

#     if not question:

#         raise HTTPException(
#             status_code=400,
#             detail="Question cannot be empty.",
#         )

#     return StreamingResponse(

#         generate_stream_events(request),

#         media_type="text/event-stream",

#         headers={
#             "Cache-Control": "no-cache, no-transform",

#             # Prevent buffering in compatible proxies
#             "X-Accel-Buffering": "no",
#         },
#     )





import json
import logging

from collections.abc import Iterator

from fastapi import (
    FastAPI,
    Request,
    HTTPException,
)

from fastapi.exceptions import (
    RequestValidationError,
)

from fastapi.middleware.cors import (
    CORSMiddleware,
)

from fastapi.responses import (
    JSONResponse,
    StreamingResponse,
)

from app.core.config import (
    APP_ENV,
    IS_PRODUCTION,
    ALLOWED_ORIGINS,
    LOG_LEVEL,
)

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
)

from app.services.chat_service import (
    ask_question,
    stream_question,
)

from app.middleware.security_middleware import (
    SecurityMiddleware,
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(

    level=getattr(
        logging,
        LOG_LEVEL,
        logging.INFO,
    ),

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
)

logger = logging.getLogger(__name__)

# Reduce unnecessary upstream HTTP logging.

logging.getLogger("httpx").setLevel(
    logging.WARNING
)


# ==========================================
# INITIALIZE FASTAPI
# ==========================================

app = FastAPI(

    title="Ask DK API",

    description=(
        "Professional AI assistant powered "
        "by conversational RAG."
    ),

    version="4.0.0",

    debug=False,

    docs_url=(
        None if IS_PRODUCTION else "/docs"
    ),

    redoc_url=(
        None if IS_PRODUCTION else "/redoc"
    ),

    openapi_url=(
        None if IS_PRODUCTION else "/openapi.json"
    ),

    # Prevent trailing-slash redirects from
    # creating unexpected API behaviour.
    redirect_slashes=False,
)


# ==========================================
# SECURITY MIDDLEWARE
# ==========================================

app.add_middleware(
    SecurityMiddleware
)


# ==========================================
# CORS MIDDLEWARE
# ==========================================

# Added after SecurityMiddleware so CORS
# wraps security responses, including 429
# and 503 errors.

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=False,

    allow_methods=[
        "GET",
        "POST",
    ],

    allow_headers=[
        "Content-Type",
        "Accept",
    ],

    expose_headers=[
        "X-Request-ID",
        "Retry-After",
    ],

    max_age=600,
)


# ==========================================
# SAFE VALIDATION ERROR HANDLER
# ==========================================

@app.exception_handler(
    RequestValidationError
)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError,
):

    # Do not return the raw user input
    # contained inside Pydantic errors.

    errors = [

        {

            "field": ".".join(
                str(part)
                for part in error["loc"]
            ),

            "message": error["msg"],
        }

        for error in exc.errors()
    ]

    return JSONResponse(

        status_code=422,

        content={

            "detail": (
                "Invalid request. Check your "
                "question and conversation history."
            ),

            "errors": errors,

            "request_id": getattr(
                request.state,
                "request_id",
                None,
            ),
        },
    )


# ==========================================
# GENERAL EXCEPTION HANDLER
# ==========================================

@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception,
):

    request_id = getattr(
        request.state,
        "request_id",
        None,
    )

    # Log exception type, not raw prompts,
    # credentials or upstream response bodies.

    logger.error(

        "Unexpected error request_id=%s type=%s",

        request_id,

        type(exc).__name__,
    )

    return JSONResponse(

        status_code=500,

        content={

            "detail": (
                "An unexpected error occurred. "
                "Please try again."
            ),

            "request_id": request_id,
        },
    )


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():

    return {

        "message": "Ask DK API is running.",

        "version": "4.0.0",
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get(
    "/api/health",
    response_model=HealthResponse,
)
def health_check():

    return HealthResponse(

        status="healthy",

        message="Ask DK API is available.",
    )


# ==========================================
# STANDARD CHAT ENDPOINT
# ==========================================

@app.post(
    "/api/chat",
    response_model=ChatResponse,
)
def chat(
    request: ChatRequest,
):

    try:

        answer = ask_question(

            question=request.question,

            history=request.history,
        )

        return ChatResponse(
            answer=answer
        )

    except Exception as exc:

        logger.error(

            "Chat generation failed type=%s",

            type(exc).__name__,
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "Unable to generate a response. "
                "Please try again."
            ),

        ) from None


# ==========================================
# FORMAT SSE EVENTS
# ==========================================

def format_sse_event(
    event_type: str,
    **data,
) -> str:

    payload = {

        "type": event_type,

        **data,
    }

    serialized_data = json.dumps(

        payload,

        ensure_ascii=False,
    )

    return f"data: {serialized_data}\n\n"


# ==========================================
# STREAM GENERATION
# ==========================================

def generate_stream_events(
    request: ChatRequest,
) -> Iterator[str]:

    answer_stream = None

    try:

        yield format_sse_event(
            "start"
        )

        answer_stream = stream_question(

            question=request.question,

            history=request.history,
        )

        for chunk in answer_stream:

            yield format_sse_event(

                "delta",

                content=chunk,
            )

        yield format_sse_event(
            "done"
        )

    except Exception as exc:

        logger.error(

            "Streaming generation failed type=%s",

            type(exc).__name__,
        )

        yield format_sse_event(

            "error",

            message=(
                "Response generation was interrupted. "
                "Please try again."
            ),
        )

    finally:

        if answer_stream is not None:

            try:

                answer_stream.close()

            except Exception as exc:

                logger.warning(

                    "Stream cleanup failed type=%s",

                    type(exc).__name__,
                )


# ==========================================
# STREAMING CHAT ENDPOINT
# ==========================================

@app.post("/api/chat/stream")
def chat_stream(
    request: ChatRequest,
):

    return StreamingResponse(

        generate_stream_events(request),

        media_type="text/event-stream",

        headers={

            "Cache-Control": (
                "no-cache, no-transform"
            ),

            "X-Accel-Buffering": "no",
        },
    )


logger.info(
    "Ask DK initialized in %s mode",
    APP_ENV,
)
