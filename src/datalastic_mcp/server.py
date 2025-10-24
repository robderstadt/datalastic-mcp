"""MCP server for Datalastic Marine AIS Data API."""

import asyncio
import json
import os
from pathlib import Path
from typing import Any, Optional

from mcp.server import Server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)
from pydantic import BaseModel, Field, AnyUrl

from .api_client import (
    DatalasticClient,
    IdentifierType,
    PortType,
    DatalasticAPIError,
    AuthenticationError,
    RateLimitError,
    NotFoundError,
)


# Tool input models
class GetVesselLocationInput(BaseModel):
    identifier_type: IdentifierType = Field(
        description="Type of vessel identifier (uuid, mmsi, or imo)"
    )
    identifier_value: str = Field(
        description="The identifier value (e.g., MMSI number like '566093000')"
    )
    detailed: bool = Field(
        default=False,
        description="Get detailed information including ETA, ATD, and draft"
    )


class GetVesselInfoInput(BaseModel):
    identifier_type: IdentifierType = Field(
        description="Type of vessel identifier (uuid, mmsi, or imo)"
    )
    identifier_value: str = Field(
        description="The identifier value"
    )


class FindVesselsInAreaInput(BaseModel):
    latitude: float = Field(
        description="Center point latitude (e.g., 51.9225 for Rotterdam)"
    )
    longitude: float = Field(
        description="Center point longitude (e.g., 4.4792 for Rotterdam)"
    )
    radius_nautical_miles: float = Field(
        description="Search radius in nautical miles (maximum 50)",
        le=50,
        gt=0
    )


class SearchPortsInput(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Port name to search for (e.g., 'rotterdam')"
    )
    fuzzy: bool = Field(
        default=False,
        description="Enable fuzzy search for similar port names"
    )
    port_type: Optional[PortType] = Field(
        default=None,
        description="Type of port to filter by"
    )
    country_iso: Optional[str] = Field(
        default=None,
        description="Two-letter country code (e.g., 'NL' for Netherlands)"
    )
    latitude: Optional[float] = Field(
        default=None,
        description="Center point latitude for geographic search"
    )
    longitude: Optional[float] = Field(
        default=None,
        description="Center point longitude for geographic search"
    )
    radius_nautical_miles: Optional[float] = Field(
        default=None,
        description="Search radius in nautical miles"
    )


class VesselIdentifier(BaseModel):
    type: IdentifierType
    value: str


class TrackMultipleVesselsInput(BaseModel):
    vessels: list[VesselIdentifier] = Field(
        description="List of vessels to track (max 100)",
        max_length=100,
        min_length=1
    )


class GetVesselHistoryInput(BaseModel):
    identifier_type: IdentifierType = Field(
        description="Type of vessel identifier (uuid, mmsi, or imo)"
    )
    identifier_value: str = Field(
        description="The identifier value"
    )
    days: Optional[int] = Field(
        default=None,
        description="Number of days of history (e.g., 5 for last 5 days)",
        ge=1
    )
    from_date: Optional[str] = Field(
        default=None,
        description="Start date in YYYY-MM-DD format (e.g., '2025-10-01')"
    )
    to_date: Optional[str] = Field(
        default=None,
        description="End date in YYYY-MM-DD format (e.g., '2025-10-24')"
    )


def get_api_key() -> str:
    """
    Get API key from environment variable or file.

    Returns:
        API key string

    Raises:
        ValueError: If API key is not found
    """
    # Try environment variable first
    api_key = os.getenv("DATALASTIC_API_KEY")
    if api_key:
        return api_key

    # Try reading from file
    api_key_file = Path("datalastic_api_key.txt")
    if api_key_file.exists():
        return api_key_file.read_text().strip()

    raise ValueError(
        "Datalastic API key not found. Set DATALASTIC_API_KEY environment "
        "variable or create datalastic_api_key.txt file with your API key."
    )


async def serve() -> None:
    """Run the Datalastic MCP server."""

    # Get API key
    try:
        api_key = get_api_key()
    except ValueError as e:
        print(f"Error: {e}")
        return

    # Initialize API client
    client = DatalasticClient(api_key)

    # Create MCP server
    server = Server("datalastic-mcp")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """List available tools."""
        return [
            Tool(
                name="get_vessel_location",
                description=(
                    "Get real-time location and status of a specific vessel. "
                    "Returns position (lat/lon), speed, course, heading, and destination. "
                    "Use 'detailed=true' to get ETA, ATD, draft, and standardized destination."
                ),
                inputSchema=GetVesselLocationInput.model_json_schema(),
            ),
            Tool(
                name="get_vessel_info",
                description=(
                    "Get detailed specifications and static information about a vessel. "
                    "Returns vessel name, type, dimensions (length, breadth), tonnage, "
                    "year built, country of registration, and other technical details."
                ),
                inputSchema=GetVesselInfoInput.model_json_schema(),
            ),
            Tool(
                name="find_vessels_in_area",
                description=(
                    "Find all vessels within a specified radius of geographic coordinates. "
                    "Useful for monitoring traffic in ports, channels, or specific ocean areas. "
                    "Maximum radius is 50 nautical miles."
                ),
                inputSchema=FindVesselsInAreaInput.model_json_schema(),
            ),
            Tool(
                name="search_ports",
                description=(
                    "Search for ports by name, type, country, or geographic location. "
                    "Returns port information including name, coordinates, timezone, "
                    "country, and UN/LOCODE. Supports fuzzy matching for port names."
                ),
                inputSchema=SearchPortsInput.model_json_schema(),
            ),
            Tool(
                name="track_multiple_vessels",
                description=(
                    "Get current status of multiple vessels at once (up to 100). "
                    "More efficient than making individual requests for each vessel. "
                    "Useful for fleet tracking or monitoring multiple vessels of interest."
                ),
                inputSchema=TrackMultipleVesselsInput.model_json_schema(),
            ),
            Tool(
                name="get_vessel_history",
                description=(
                    "Get historical position data for a vessel over time. "
                    "Returns position history with timestamps, coordinates, speed, course, heading, and destination. "
                    "Specify either 'days' (e.g., last 5 days) OR date range with 'from_date' and 'to_date'. "
                    "Historical data available since August 10, 2021."
                ),
                inputSchema=GetVesselHistoryInput.model_json_schema(),
            ),
            Tool(
                name="get_server_stats",
                description=(
                    "Get server statistics including cache hit rate, request count, "
                    "and rate limit information. Useful for monitoring API usage."
                ),
                inputSchema={},
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: Any) -> list[TextContent]:
        """Handle tool calls."""
        try:
            if name == "get_vessel_location":
                args = GetVesselLocationInput(**arguments)
                result = await client.get_vessel_location(
                    args.identifier_type,
                    args.identifier_value,
                    args.detailed
                )
                return [TextContent(type="text", text=str(result))]

            elif name == "get_vessel_info":
                args = GetVesselInfoInput(**arguments)
                result = await client.get_vessel_info(
                    args.identifier_type,
                    args.identifier_value
                )
                return [TextContent(type="text", text=str(result))]

            elif name == "find_vessels_in_area":
                args = FindVesselsInAreaInput(**arguments)
                result = await client.find_vessels_in_area(
                    args.latitude,
                    args.longitude,
                    args.radius_nautical_miles
                )
                return [TextContent(type="text", text=str(result))]

            elif name == "search_ports":
                args = SearchPortsInput(**arguments)
                result = await client.search_ports(
                    name=args.name,
                    fuzzy=args.fuzzy,
                    port_type=args.port_type,
                    country_iso=args.country_iso,
                    latitude=args.latitude,
                    longitude=args.longitude,
                    radius_nautical_miles=args.radius_nautical_miles
                )
                return [TextContent(type="text", text=str(result))]

            elif name == "track_multiple_vessels":
                args = TrackMultipleVesselsInput(**arguments)
                vessel_list = [
                    {"type": v.type.value, "value": v.value}
                    for v in args.vessels
                ]
                result = await client.track_multiple_vessels(vessel_list)
                return [TextContent(type="text", text=str(result))]

            elif name == "get_vessel_history":
                args = GetVesselHistoryInput(**arguments)
                result = await client.get_vessel_history(
                    args.identifier_type,
                    args.identifier_value,
                    days=args.days,
                    from_date=args.from_date,
                    to_date=args.to_date
                )
                return [TextContent(type="text", text=str(result))]

            elif name == "get_server_stats":
                # Get cache and rate limit stats
                cache_stats = client.get_cache_stats()
                rate_limit_info = client.get_rate_limit_info()

                stats = {
                    "cache": cache_stats if cache_stats else "disabled",
                    "rate_limit": rate_limit_info,
                }

                return [TextContent(
                    type="text",
                    text=json.dumps(stats, indent=2)
                )]

            else:
                raise ValueError(f"Unknown tool: {name}")

        except AuthenticationError as e:
            return [TextContent(
                type="text",
                text=f"Authentication Error: {str(e)}\n\n"
                     "Please check that your Datalastic API key is valid. "
                     "You can get an API key at https://datalastic.com/"
            )]
        except RateLimitError as e:
            return [TextContent(
                type="text",
                text=f"Rate Limit Error: {str(e)}\n\n"
                     "Please wait a moment before making more requests."
            )]
        except NotFoundError as e:
            return [TextContent(
                type="text",
                text=f"Not Found: {str(e)}\n\n"
                     "The requested vessel or port could not be found. "
                     "Please check your identifiers and try again."
            )]
        except DatalasticAPIError as e:
            return [TextContent(
                type="text",
                text=f"API Error: {str(e)}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )]

    @server.list_resources()
    async def list_resources() -> list[Resource]:
        """
        List available resources.

        Resources provide real-time data access through URIs:
        - vessel://<type>/<value> - Real-time vessel data
        - area://<lat>/<lon>/<radius> - Vessels in geographic area
        """
        return [
            Resource(
                uri="vessel://mmsi/566093000",
                name="Example: MAERSK CHENNAI vessel data",
                description="Real-time data for vessel with MMSI 566093000. "
                           "Replace with any vessel MMSI, IMO, or UUID.",
                mimeType="application/json",
            ),
            Resource(
                uri="area://51.9225/4.4792/10",
                name="Example: Rotterdam area vessels",
                description="All vessels within 10 nautical miles of Rotterdam. "
                           "Replace with any lat/lon/radius.",
                mimeType="application/json",
            ),
        ]

    @server.read_resource()
    async def read_resource(uri: AnyUrl) -> str:
        """
        Read a resource by URI.

        Supported URI schemes:
        - vessel://<identifier_type>/<identifier_value>
        - area://<latitude>/<longitude>/<radius>
        """
        uri_str = str(uri)

        try:
            if uri_str.startswith("vessel://"):
                # Parse vessel URI: vessel://mmsi/566093000
                parts = uri_str.replace("vessel://", "").split("/")
                if len(parts) != 2:
                    raise ValueError(
                        "Invalid vessel URI format. Expected: vessel://<type>/<value>"
                    )

                identifier_type_str, identifier_value = parts

                # Convert string to IdentifierType enum
                try:
                    identifier_type = IdentifierType(identifier_type_str.lower())
                except ValueError:
                    raise ValueError(
                        f"Invalid identifier type: {identifier_type_str}. "
                        f"Must be one of: uuid, mmsi, imo"
                    )

                # Get vessel data
                result = await client.get_vessel_location(
                    identifier_type,
                    identifier_value,
                    detailed=True
                )

                return json.dumps(result, indent=2)

            elif uri_str.startswith("area://"):
                # Parse area URI: area://51.9225/4.4792/10
                parts = uri_str.replace("area://", "").split("/")
                if len(parts) != 3:
                    raise ValueError(
                        "Invalid area URI format. Expected: area://<lat>/<lon>/<radius>"
                    )

                try:
                    latitude = float(parts[0])
                    longitude = float(parts[1])
                    radius = float(parts[2])
                except ValueError:
                    raise ValueError(
                        "Invalid coordinates or radius. Must be numeric values."
                    )

                if radius > 50:
                    raise ValueError("Radius cannot exceed 50 nautical miles")

                # Get vessels in area
                result = await client.find_vessels_in_area(
                    latitude,
                    longitude,
                    radius
                )

                return json.dumps(result, indent=2)

            else:
                raise ValueError(
                    f"Unsupported URI scheme. Supported schemes: vessel://, area://"
                )

        except DatalasticAPIError as e:
            error_result = {
                "error": str(e),
                "uri": uri_str
            }
            return json.dumps(error_result, indent=2)

    # Run the server
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

    # Clean up
    await client.close()


def main():
    """Main entry point."""
    asyncio.run(serve())


if __name__ == "__main__":
    main()
