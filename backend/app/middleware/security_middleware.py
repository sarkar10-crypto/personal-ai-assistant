
import logging
import time

from uuid import uuid4

from starlette.datastructures import (
    Headers,
    MutableHeaders,
)

from starlette.responses import JSONResponse

from starlette.types import (
    ASGIApp,
    Scope,
    Receive,
    Send,
    Message,
)

from app.core.config import (
    MAX_REQUEST_BODY_BYTES,
)

from app.core.security import (
    SECURITY_HEADERS,
    get_client_identifier,
)

from app.services.rate_limit_service import (
    rate_limiter,
    concurrency_limiter,
)


logger = logging.getLogger(__name__)


# ==========================================
# PROTECTED API ROUTES
# ==========================================

PROTECTED_PATHS = {

    "/api/chat",

    "/api/chat/stream",
}


# ==========================================
# SECURITY MIDDLEWARE
# ==========================================

class SecurityMiddleware:

    def __init__(self, app: ASGIApp):

        self.app = app


    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ):

        if scope["type"] != "http":

            await self.app(
                scope,
                receive,
                send,
            )

            return


        # ----------------------------------
        # REQUEST METADATA
        # ----------------------------------

        request_id = str(uuid4())

        start_time = time.perf_counter()

        method = scope.get("method", "")

        path = scope.get("path", "")

        status_code = 500

        acquired_slot = False

        client_id = get_client_identifier(
            scope
        )

        scope.setdefault("state", {})

        scope["state"]["request_id"] = (
            request_id
        )


        # ----------------------------------
        # ADD SECURITY RESPONSE HEADERS
        # ----------------------------------

        async def secure_send(
            message: Message,
        ):

            nonlocal status_code

            if (
                message["type"]
                == "http.response.start"
            ):

                status_code = message["status"]

                headers = MutableHeaders(
                    scope=message
                )

                for name, value in (
                    SECURITY_HEADERS.items()
                ):

                    headers[name] = value

                headers["X-Request-ID"] = (
                    request_id
                )

            await send(message)


        # ----------------------------------
        # SAFE ERROR RESPONSE
        # ----------------------------------

        async def reject(
            status: int,
            detail: str,
            retry_after: int | None = None,
        ):

            headers = {}

            if retry_after is not None:

                headers["Retry-After"] = str(
                    retry_after
                )

            response = JSONResponse(

                status_code=status,

                content={

                    "detail": detail,

                    "request_id": request_id,
                },

                headers=headers,
            )

            await response(
                scope,
                receive,
                secure_send,
            )


        try:

            # ------------------------------
            # PROTECT AI GENERATION ROUTES
            # ------------------------------

            is_protected = (

                method == "POST"

                and path.rstrip("/") in PROTECTED_PATHS
            )

            if not is_protected:

                await self.app(
                    scope,
                    receive,
                    secure_send,
                )

                return


            request_headers = Headers(
                scope=scope
            )


            # ------------------------------
            # CONTENT TYPE VALIDATION
            # ------------------------------

            content_type = request_headers.get(
                "content-type",
                "",
            ).split(";")[0].strip().lower()

            if content_type != "application/json":

                await reject(
                    415,
                    "Content-Type must be application/json.",
                )

                return


            # ------------------------------
            # CHECK DECLARED BODY SIZE
            # ------------------------------

            content_length = request_headers.get(
                "content-length"
            )

            if content_length is not None:

                try:

                    declared_size = int(
                        content_length
                    )

                    if declared_size < 0:

                        raise ValueError()

                except ValueError:

                    await reject(
                        400,
                        "Invalid Content-Length.",
                    )

                    return

                if (
                    declared_size
                    > MAX_REQUEST_BODY_BYTES
                ):

                    await reject(
                        413,
                        "Request body is too large.",
                    )

                    return


            # ------------------------------
            # RATE LIMIT CHECK
            # ------------------------------

            result = rate_limiter.check(
                client_id
            )

            if not result.allowed:

                await reject(

                    429,

                    result.reason,

                    result.retry_after,
                )

                return


            # ------------------------------
            # READ AND LIMIT ACTUAL BODY
            # ------------------------------

            body = bytearray()

            while True:

                message = await receive()

                if (
                    message["type"]
                    == "http.disconnect"
                ):

                    status_code = 499

                    return

                if (
                    message["type"]
                    != "http.request"
                ):

                    continue

                chunk = message.get(
                    "body",
                    b"",
                )

                if (
                    len(body) + len(chunk)
                    > MAX_REQUEST_BODY_BYTES
                ):

                    await reject(
                        413,
                        "Request body is too large.",
                    )

                    return

                body.extend(chunk)

                if not message.get(
                    "more_body",
                    False,
                ):

                    break


            # ------------------------------
            # REPLAY BODY FOR FASTAPI
            # ------------------------------

            body_delivered = False

            async def replay_receive():

                nonlocal body_delivered

                if not body_delivered:

                    body_delivered = True

                    return {

                        "type": "http.request",

                        "body": bytes(body),

                        "more_body": False,
                    }

                # Preserve disconnect notifications
                # for streaming responses.

                return await receive()


            # ------------------------------
            # CONCURRENCY CHECK
            # ------------------------------

            acquired_slot = (
                concurrency_limiter.acquire(
                    client_id
                )
            )

            if not acquired_slot:

                await reject(

                    503,

                    "Server is busy. Please try again shortly.",

                    retry_after=5,
                )

                return


            # ------------------------------
            # EXECUTE APPLICATION
            # ------------------------------

            await self.app(

                scope,

                replay_receive,

                secure_send,
            )


        finally:

            # Release only after the complete
            # response lifecycle has finished.

            if acquired_slot:

                concurrency_limiter.release(
                    client_id
                )

            duration_ms = (

                time.perf_counter()
                - start_time

            ) * 1000

            logger.info(

                "request_id=%s method=%s "
                "route=%s status=%s duration_ms=%.2f",

                request_id,

                method,

                path if path in {
                    "/",
                    "/api/health",
                    "/api/chat",
                    "/api/chat/stream",
                    "/docs",
                    "/openapi.json",
                } else "other",

                status_code,

                duration_ms,
            )
