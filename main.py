import os
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Instagram MCP Server")

GRAPH_VERSION = os.getenv("GRAPH_VERSION", "v24.0")
ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")


def api_url(path: str) -> str:
    return f"https://graph.facebook.com/{GRAPH_VERSION}/{path}"


@mcp.tool()
async def get_instagram_account() -> dict:
    """Get the connected Instagram account information."""
    if not ACCESS_TOKEN:
        return {"error": "INSTAGRAM_ACCESS_TOKEN is not configured"}

    params = {
        "fields": "id,username,name,profile_picture_url,followers_count,media_count",
        "access_token": ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(api_url("me"), params=params)

    return response.json()


@mcp.tool()
async def list_media(limit: int = 10) -> dict:
    """List recent Instagram media."""
    if not ACCESS_TOKEN:
        return {"error": "INSTAGRAM_ACCESS_TOKEN is not configured"}

    params = {
        "fields": "id,caption,media_type,media_url,permalink,timestamp",
        "limit": limit,
        "access_token": ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(api_url("me/media"), params=params)

    return response.json()


@mcp.tool()
async def get_media(media_id: str) -> dict:
    """Get information about a specific Instagram media item."""
    if not ACCESS_TOKEN:
        return {"error": "INSTAGRAM_ACCESS_TOKEN is not configured"}

    params = {
        "fields": "id,caption,media_type,media_url,permalink,timestamp",
        "access_token": ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(api_url(media_id), params=params)

    return response.json()


@mcp.tool()
async def create_reel_container(
    video_url: str,
    caption: str = ""
) -> dict:
    """Create an Instagram Reel publishing container."""
    if not ACCESS_TOKEN:
        return {"error": "INSTAGRAM_ACCESS_TOKEN is not configured"}

    params = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            api_url("me/media"),
            params=params
        )

    return response.json()


@mcp.tool()
async def publish_media_container(creation_id: str) -> dict:
    """Publish an Instagram media container."""
    if not ACCESS_TOKEN:
        return {"error": "INSTAGRAM_ACCESS_TOKEN is not configured"}

    params = {
        "creation_id": creation_id,
        "access_token": ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            api_url("me/media_publish"),
            params=params
        )

    return response.json()


@mcp.tool()
async def create_and_publish_reel(
    video_url: str,
    caption: str = ""
) -> dict:
    """Create a Reel container and publish it."""
    container = await create_reel_container(video_url, caption)

    if "id" not in container:
        return {
            "step": "create_container",
            "result": container
        }

    creation_id = container["id"]

    result = await publish_media_container(creation_id)

    return {
        "creation_id": creation_id,
        "publish_result": result
    }


if __name__ == "__main__":
    port = int(os.getenv("PORT", "10000"))
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=port
      )
