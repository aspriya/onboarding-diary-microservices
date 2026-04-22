"""Reverse proxy routes for the API gateway."""

import httpx
from fastapi import APIRouter, Request, Response

from app.config import ROUTES

router = APIRouter()

PUBLIC_PATHS = {
    "/api/auth/register",
    "/api/auth/login",
}


def match_service_url(path: str) -> str | None:
    """Find the matching service URL for the given path."""
    for prefix, url in sorted(ROUTES.items(), key=lambda x: -len(x[0])):
        if path.startswith(prefix):
            return url
    return None


@router.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
)
async def proxy(request: Request, path: str) -> Response:
    """Proxy requests to the appropriate backend service."""
    full_path = f"/{path}"

    service_url = match_service_url(full_path)
    if service_url is None:
        return Response(
            content='{"error": {"code": "NOT_FOUND", "message": "No service found for this path"}}',
            status_code=404,
            media_type="application/json",
        )

    target_url = f"{service_url}{full_path}"

    headers = dict(request.headers)
    headers.pop("host", None)

    if hasattr(request.state, "user_id"):
        headers["X-User-Id"] = request.state.user_id
        headers["X-User-Email"] = request.state.user_email
        headers["X-User-Role"] = request.state.user_role

    body = await request.body()

    params = dict(request.query_params)

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
                params=params,
            )
        except httpx.ConnectError:
            return Response(
                content='{"error": {"code": "SERVICE_UNAVAILABLE", "message": "Backend service unavailable"}}',
                status_code=503,
                media_type="application/json",
            )

    excluded_headers = {"content-encoding", "content-length", "transfer-encoding", "connection"}
    response_headers = {
        k: v for k, v in response.headers.items() if k.lower() not in excluded_headers
    }

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
        media_type=response.headers.get("content-type"),
    )
