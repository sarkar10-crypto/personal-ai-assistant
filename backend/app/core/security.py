
import ipaddress
import unicodedata

from starlette.types import Scope


# ==========================================
# IDENTIFY CLIENT
# ==========================================

def get_client_identifier(scope: Scope) -> str:
    """
    Use the client address provided by ASGI.

    Do not directly trust arbitrary forwarded
    headers supplied by visitors.
    """

    client = scope.get("client")

    if not client:

        return "unknown-client"

    address = client[0]

    try:

        parsed_address = ipaddress.ip_address(
            address
        )

        # Group IPv6 clients by /64 to make
        # simple address rotation less effective.

        if isinstance(
            parsed_address,
            ipaddress.IPv6Address,
        ):

            if parsed_address.ipv4_mapped:

                return str(
                    parsed_address.ipv4_mapped
                )

            return str(

                ipaddress.ip_network(
                    f"{parsed_address}/64",
                    strict=False,
                )
            )

        return str(parsed_address)

    except ValueError:

        return "unknown-client"


# ==========================================
# VALIDATE AND NORMALIZE USER TEXT
# ==========================================

def normalize_user_text(text: str) -> str:

    normalized = unicodedata.normalize(
        "NFC",
        text,
    ).strip()

    if not normalized:

        raise ValueError(
            "Message cannot be empty."
        )


    # Reject control characters while allowing
    # normal line breaks and tabs.

    for character in normalized:

        if (
            unicodedata.category(character) == "Cc"
            and character not in "\n\r\t"
        ):

            raise ValueError(
                "Message contains invalid characters."
            )

    return normalized


# ==========================================
# SECURITY HEADERS
# ==========================================

SECURITY_HEADERS = {

    "X-Content-Type-Options": "nosniff",

    "X-Frame-Options": "DENY",

    "Referrer-Policy": "no-referrer",

    "Permissions-Policy": (
        "camera=(), microphone=(), geolocation=()"
    ),

    "Cache-Control": "no-store, no-transform",
}
