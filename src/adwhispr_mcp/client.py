"""Connection helper for the AdWhispr MCP endpoint."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from mcp import ClientSession
from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

ADWHISPR_MCP_URL = "https://adwhispr.com/api/mcp"


@asynccontextmanager
async def adwhispr_session(
    token: str | None = None,
    url: str = ADWHISPR_MCP_URL,
) -> AsyncIterator[ClientSession]:
    """Open an initialized MCP session against the AdWhispr endpoint.

    `token` is sent as a Bearer token when set; AdWhispr may require one
    for account-scoped tools such as save_my_brand/find_competitors.
    """
    headers = {"Authorization": f"Bearer {token}"} if token else None

    async with create_mcp_http_client(headers=headers) as http_client:
        async with streamable_http_client(url, http_client=http_client) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                yield session
