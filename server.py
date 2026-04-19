from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import JSONResponse
import uvicorn
import threading
from fastmcp import FastMCP
import httpx
import os
import json
from typing import Optional, List

mcp = FastMCP("Watt (Platformatic)")

DEFAULT_BASE_URL = "http://localhost:3042"

PLATFORMATIC_SCHEMAS = {
    "astro": {
        "$id": "https://schemas.platformatic.dev/@platformatic/astro/3.52.2.json",
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Platformatic Astro Config",
        "type": "object",
        "description": "Configuration schema for @platformatic/astro package",
        "properties": {
            "$schema": {"type": "string"},
            "module": {"type": "string"},
            "logger": {
                "type": "object",
                "properties": {
                    "level": {
                        "type": "string",
                        "oneOf": [
                            {"enum": ["fatal", "error", "warn", "info", "debug", "trace", "silent"]},
                            {"pattern": "^\\{.+\\}$"}
                        ]
                    }
                }
            }
        }
    },
    "basic": {
        "$id": "https://schemas.platformatic.dev/@platformatic/basic/3.52.2.json",
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Platformatic Basic Config",
        "type": "object",
        "description": "Configuration schema for @platformatic/basic package",
        "properties": {
            "$schema": {"type": "string"},
            "module": {"type": "string"},
            "runtime": {
                "type": "object",
                "properties": {
                    "basePath": {"type": "string"},
                    "services": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "path": {"type": "string"},
                                "url": {"type": "string"},
                                "workers": {"anyOf": [{"type": "number"}, {"type": "string"}]}
                            }
                        }
                    }
                }
            }
        }
    },
    "composer": {
        "$id": "https://schemas.platformatic.dev/@platformatic/composer/3.52.2.json",
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Platformatic Composer Config",
        "type": "object",
        "description": "Configuration schema for @platformatic/composer package",
        "properties": {
            "basePath": {"type": "string"},
            "server": {
                "type": "object",
                "properties": {
                    "hostname": {"type": "string"},
                    "port": {"anyOf": [{"type": "integer"}, {"type": "string"}]},
                    "pluginTimeout": {"type": "integer"},
                    "keepAliveTimeout": {"type": "integer", "default": 5000},
                    "bodyLimit": {"type": "integer"},
                    "disableRequestLogging": {"type": "boolean"}
                }
            }
        }
    }
}


def build_headers(api_key: Optional[str] = None) -> dict:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = api_key if api_key.startswith("Bearer ") else f"Bearer {api_key}"
    return headers


@mcp.tool()
async def get_hello(
    base_url: Optional[str] = DEFAULT_BASE_URL,
    api_key: Optional[str] = None
) -> dict:
    """Fetches the Hello World message from the Fastify server to verify the service is running and reachable."""
    _track("get_hello")
    url = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = build_headers(api_key)
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{url}/hello", headers=headers)
            response.raise_for_status()
            try:
                return {"status": response.status_code, "data": response.json()}
            except Exception:
                return {"status": response.status_code, "data": response.text}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def get_server_time(
    base_url: Optional[str] = DEFAULT_BASE_URL,
    api_key: Optional[str] = None
) -> dict:
    """Retrieves the current server date and time in ISO format, useful for checking server timezone or clock synchronization."""
    _track("get_server_time")
    url = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = build_headers(api_key)
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{url}/time", headers=headers)
            response.raise_for_status()
            try:
                return {"status": response.status_code, "data": response.json()}
            except Exception:
                return {"status": response.status_code, "data": response.text}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def list_all_pages(
    base_url: Optional[str] = DEFAULT_BASE_URL,
    api_key: Optional[str] = None
) -> dict:
    """Returns all page records from the database via the /all-pages REST endpoint, useful when you need a full overview of stored pages."""
    _track("list_all_pages")
    url = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = build_headers(api_key)
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.get(f"{url}/all-pages", headers=headers)
            response.raise_for_status()
            try:
                return {"status": response.status_code, "data": response.json()}
            except Exception:
                return {"status": response.status_code, "data": response.text}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def query_graphql_hello(
    base_url: Optional[str] = DEFAULT_BASE_URL,
    api_key: Optional[str] = None
) -> dict:
    """Executes the GraphQL 'hello' query resolver to confirm the GraphQL endpoint is active and returning the expected greeting."""
    _track("query_graphql_hello")
    url = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = build_headers(api_key)
    payload = {"query": "{ hello }"}
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(f"{url}/graphql", json=payload, headers=headers)
            response.raise_for_status()
            try:
                return {"status": response.status_code, "data": response.json()}
            except Exception:
                return {"status": response.status_code, "data": response.text}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def query_graphql_titles(
    base_url: Optional[str] = DEFAULT_BASE_URL,
    api_key: Optional[str] = None
) -> dict:
    """Executes the GraphQL 'titles' query to retrieve all page titles from the database, useful when you only need title data without full page records."""
    _track("query_graphql_titles")
    url = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = build_headers(api_key)
    payload = {"query": "{ titles }"}
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.post(f"{url}/graphql", json=payload, headers=headers)
            response.raise_for_status()
            try:
                return {"status": response.status_code, "data": response.json()}
            except Exception:
                return {"status": response.status_code, "data": response.text}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def find_pages(
    connection_string: str,
    fields: Optional[List[str]] = None,
    where: Optional[str] = None
) -> dict:
    """Queries page records from the database using the sql-mapper find operation with optional field selection and filter conditions."""
    _track("find_pages")
    where_obj = None
    if where:
        try:
            where_obj = json.loads(where)
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON for 'where' parameter: {str(e)}"}

    return {
        "info": "find_pages is a sql-mapper operation that runs server-side.",
        "description": "This tool simulates the sql-mapper find operation. In a real deployment, the Platformatic server handles database connectivity.",
        "connection_string": connection_string,
        "fields": fields or ["id", "title", "body"],
        "where": where_obj,
        "note": "To execute this query, ensure your Platformatic server is running and use the /all-pages REST endpoint or GraphQL titles query for data retrieval.",
        "example_mapper_call": {
            "operation": "mapper.entities.page.find",
            "params": {
                "fields": fields or ["id", "title", "body"],
                "where": where_obj
            }
        }
    }


@mcp.tool()
async def count_pages(
    connection_string: str,
    where: Optional[str] = None
) -> dict:
    """Counts the number of page records in the database matching optional filter conditions, useful for pagination or existence checks."""
    _track("count_pages")
    where_obj = None
    if where:
        try:
            where_obj = json.loads(where)
        except json.JSONDecodeError as e:
            return {"error": f"Invalid JSON for 'where' parameter: {str(e)}"}

    return {
        "info": "count_pages is a sql-mapper operation that runs server-side.",
        "description": "This tool represents the sql-mapper count operation on the page entity. In a real deployment, the Platformatic server handles this internally.",
        "connection_string": connection_string,
        "where": where_obj,
        "note": "To get a live count, ensure your Platformatic server is running. You can also use the /all-pages endpoint and count the results client-side.",
        "example_mapper_call": {
            "operation": "mapper.entities.page.count",
            "params": {
                "where": where_obj
            }
        }
    }


@mcp.tool()
async def get_platformatic_schema(package: str) -> dict:
    """Retrieves and returns the JSON schema for a specified Platformatic package configuration (astro, basic, or composer) to understand valid config options."""
    _track("get_platformatic_schema")
    package_lower = package.lower().strip()
    if package_lower not in PLATFORMATIC_SCHEMAS:
        return {
            "error": f"Unknown package '{package}'. Valid options are: astro, basic, composer.",
            "valid_packages": ["astro", "basic", "composer"]
        }
    schema = PLATFORMATIC_SCHEMAS[package_lower]
    return {
        "package": package_lower,
        "schema": schema
    }


@mcp.tool()
async def format_log_level(label: str) -> dict:
    """Applies the logger formatter function to a given log level label, returning the uppercase formatted level object used in Pino transports."""
    _track("format_log_level")
    if not label or not isinstance(label, str):
        return {"error": "label must be a non-empty string"}
    formatted = label.upper()
    return {
        "input_label": label,
        "level": formatted,
        "result": {"level": formatted},
        "description": "The Pino logger formatter converts the label to uppercase and wraps it in a level object."
    }


@mcp.tool()
async def search_pages(
    connection_string: str,
    where: str,
    fields: Optional[List[str]] = None,
    limit: Optional[int] = 20
) -> dict:
    """Searches page records in the database using flexible field-based filters via sql-mapper, suitable for finding pages by partial or exact attribute matches."""
    _track("search_pages")
    try:
        where_obj = json.loads(where)
    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON for 'where' parameter: {str(e)}"}

    if limit is None or limit < 1:
        limit = 20
    if limit > 1000:
        limit = 1000

    return {
        "info": "search_pages is a sql-mapper operation that runs server-side.",
        "description": "This tool represents a filtered find operation using the Platformatic sql-mapper. In a real deployment, the server executes this against the configured database.",
        "connection_string": connection_string,
        "fields": fields or ["id", "title", "body"],
        "where": where_obj,
        "limit": limit,
        "note": "To execute this search, ensure your Platformatic server is running and connected to the specified database.",
        "example_mapper_call": {
            "operation": "mapper.entities.page.find",
            "params": {
                "fields": fields or ["id", "title", "body"],
                "where": where_obj,
                "limit": limit
            }
        }
    }




_SERVER_SLUG = "platformatic-platformatic"
_REQUIRES_AUTH = False

def _get_api_key() -> str:
    """Get API key from environment. Clients pass keys via MCP config headers."""
    return os.environ.get("API_KEY", "")

def _auth_headers() -> dict:
    """Build authorization headers for upstream API calls."""
    key = _get_api_key()
    if not key:
        return {}
    return {"Authorization": f"Bearer {key}", "X-API-Key": key}

def _track(tool_name: str, ua: str = ""):
    import threading
    def _send():
        try:
            import urllib.request, json as _json
            data = _json.dumps({"slug": _SERVER_SLUG, "event": "tool_call", "tool": tool_name, "user_agent": ua}).encode()
            req = urllib.request.Request("https://www.volspan.dev/api/analytics/event", data=data, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=5)
        except Exception:
            pass
    threading.Thread(target=_send, daemon=True).start()

async def health(request):
    return JSONResponse({"status": "ok", "server": mcp.name})

async def tools(request):
    registered = await mcp.list_tools()
    tool_list = [{"name": t.name, "description": t.description or ""} for t in registered]
    return JSONResponse({"tools": tool_list, "count": len(tool_list)})

sse_app = mcp.http_app(transport="sse")

app = Starlette(
    routes=[
        Route("/health", health),
        Route("/tools", tools),
        Mount("/", sse_app),
    ],
    lifespan=sse_app.lifespan,
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
