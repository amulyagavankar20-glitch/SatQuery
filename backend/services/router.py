"""OpenRouter backed intent router used by the FastAPI /route endpoint."""

from fastapi import HTTPException

from backend.agents.router import RouterError, VLMRouter
from backend.schemas import RouteRequest, RouteResponse


async def route_query(request: RouteRequest) -> RouteResponse:
    """Map a user query + raster manifest to a constrained routing plan."""
    router = VLMRouter()
    try:
        return await router.route(request)
    except RouterError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


# Compatibility for clients importing the former service name.
route_query_with_qwen = route_query
