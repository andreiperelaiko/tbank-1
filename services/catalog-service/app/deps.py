from uuid import UUID

from fastapi import Header, HTTPException, status


async def require_seller_id(
    x_seller_id: str | None = Header(default=None, alias="X-Seller-Id"),
) -> UUID:
    """Extract seller identity.

    In production this id is derived from a verified JWT issued by Keycloak
    and validated at the API Gateway. For the demo we accept it as a header
    so the service is trivially testable via curl.
    """
    if not x_seller_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-Seller-Id header is required",
        )
    try:
        return UUID(x_seller_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Seller-Id must be a valid UUID",
        ) from exc
