# it is a weather consuming MCP server
# it will connect woth the xternal tools 

from typing import Any
import httpx2
from mcp.server import MCPServer
from mcp.server.fastmcp import FastMCPServer

# initilise the erver 

mcp = MCPServer("Weather")


# constants

NWS_API_BASE_URL = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"




# API Call
async def make_nws_request(url: str) -> dict[str, Any] | None:
    """
    Make a request to the NWS API and return the JSON response.
    """
    headers = {"User-Agent": USER_AGENT,
               "Accept": "application/ld+json"}

    async with httpx2.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except httpx2.HTTPStatusError as e:
            mcp.logger.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
        except httpx2.RequestError as e:
            mcp.logger.error(f"Request error occurred: {e}")
        except Exception as e:
            mcp.logger.error(f"An unexpected error occurred: {e}")
    return None


# output format getting from the API Call
def format_alart(feature: dict) -> str:
    """
    Format a single alert feature into a readable string.
    """
    Props = feature["properties"]
    return f"""
      Event: {Props.get("event", 'unknown')}
      Area: {Props.get("areaDesc", 'unknown')}
      Severity: {Props.get("severity", 'unknown')}
      Description: {Props.get("description", 'unknown')}
      """

# define or call service 

@mcp.tool()
async def get_weather_alerts(state: str) -> str:
    """
    Get weather alerts for a given state.
    """
    url = f"{NWS_API_BASE_URL}/alerts/active?area={state.upper()}"
    data = await make_nws_request(url)
    
    if not data or "features" not in data:
        return "No alerts found or an error occurred."

    alerts = data["features"]
    if not alerts:
        return "No active weather alerts for this state."

    formatted_alerts = [format_alart(alert) for alert in alerts]
    return "\n".join(formatted_alerts)