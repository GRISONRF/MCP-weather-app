from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("weather")

# Constants
OPENMETEO_API_BASE = "https://api.open-meteo.com/v1"
USER_AGENT = "weather-app/1.0"

# Helper function to make a request to the Open-Meteo API
async def make_openmeteo_request(url: str) -> dict[str, Any] | None:
    """Make a request to the Open-Meteo API with proper error handling."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Request Error: {e}") # This will show up in your terminal
        return None


@mcp.tool()
async def get_current_weather(latitude: float, longitude: float) -> dict:
    """Get current weather for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    
    url = f"{OPENMETEO_API_BASE}/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,is_day,showers,cloud_cover,wind_speed_10m,wind_direction_10m,pressure_msl,snowfall,precipitation,relative_humidity_2m,apparent_temperature,rain,weather_code,surface_pressure,wind_gusts_10m"
    
    data = await make_openmeteo_request(url)

    if not data:
        return "Unable to fetch current weather data for this location."

    return data


@mcp.tool()
async def get_hourly_forecast(latitude: float, longitude: float, start_date: str | None = None, end_date: str | None = None) -> dict:
    """ Get 7 days forecast for the specified location by hour, with an optional argument for the range of the forecast
    
    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
        Optional:
            start_date: Start date for the forecast in YYYY-MM-DD format
            end_date: End date for the forecast in YYYY-MM-DD format
    """
    url = f"{OPENMETEO_API_BASE}/forecast?latitude={latitude}&longitude={longitude}&hourly=temperature_2m,rain"

    if start_date != None:
        url += "&start_date={start_date}"
    if end_date != None:
        url += "&end_date={end_date}"
    
    data = await make_openmeteo_request(url)

    if not data:
        return "Unable to fetch current weather data for this location."

    return data

@mcp.tool()
async def get_daily_forecast(latitude: float, longitude: float, start_date: str | None = None, end_date: str | None = None) -> dict:
    """ Get 7 days forecast for the specified location by day, with an optional argument for the range of the forecast
    
    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
        Optional:
            start_date: Start date for the forecast in YYYY-MM-DD format
            end_date: End date for the forecast in YYYY-MM-DD format
    """
    url = f"{OPENMETEO_API_BASE}/forecast?latitude={latitude}&longitude={longitude}&daily=temperature_2m_max,temperature_2m_min,rain_sum&timezone=auto"

    if start_date != None:
        url += f"&start_date={start_date}"
    if end_date != None:
        url += f"&end_date={end_date}"
    
    data = await make_openmeteo_request(url)

    if not data:
        return "Unable to fetch current weather data for this location."

    return data



if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')