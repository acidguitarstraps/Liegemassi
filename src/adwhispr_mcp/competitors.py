"""Implements AdWhispr's "find competitors" workflow over MCP.

Mirrors the flow AdWhispr's own tool guide describes: check for a saved
brand first, save one if the caller supplies a product URL or description,
then ask AdWhispr for verified competitors currently running ads.
"""

import json
from typing import Any

from mcp import ClientSession
from mcp.types import CallToolResult, TextContent

from .client import adwhispr_session


def _tool_result_to_data(result: CallToolResult) -> Any:
    if result.isError:
        text = "; ".join(
            block.text for block in result.content if isinstance(block, TextContent)
        )
        raise RuntimeError(f"AdWhispr tool call failed: {text or 'unknown error'}")

    if result.structuredContent is not None:
        return result.structuredContent

    text_blocks = [block.text for block in result.content if isinstance(block, TextContent)]
    joined = "\n".join(text_blocks)
    try:
        return json.loads(joined)
    except (json.JSONDecodeError, ValueError):
        return joined


async def _brand_is_saved(session: ClientSession) -> Any | None:
    result = await session.call_tool("get_my_brand", {})
    data = _tool_result_to_data(result)
    if not data:
        return None
    if isinstance(data, dict) and not data.get("brand") and not data.get("name"):
        return None
    return data


async def find_competitors_workflow(
    brand: str | None = None,
    token: str | None = None,
) -> Any:
    """Run the find-competitors workflow against the live AdWhispr MCP server.

    `brand` is a product page URL or a plain description of the user's
    business; it is only used if AdWhispr has no brand saved yet.
    Returns find_competitors' raw result data (verified advertisers first).
    """
    async with adwhispr_session(token=token) as session:
        existing = await _brand_is_saved(session)

        if existing is None:
            if not brand:
                raise ValueError(
                    "No brand saved on AdWhispr yet; pass `brand` "
                    "(a product URL or a short description of the business)."
                )
            save_result = await session.call_tool("save_my_brand", {"brand": brand})
            _tool_result_to_data(save_result)

        competitors_result = await session.call_tool("find_competitors", {})
        return _tool_result_to_data(competitors_result)
