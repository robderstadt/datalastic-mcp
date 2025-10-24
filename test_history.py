"""Test vessel history API."""

import asyncio
from pathlib import Path
from src.datalastic_mcp.api_client import DatalasticClient, IdentifierType


async def test_history():
    """Test the vessel history endpoint."""

    print("Testing Vessel History API\n")
    print("=" * 60)

    # Load API key
    api_key = Path("datalastic_api_key.txt").read_text().strip()
    client = DatalasticClient(api_key)

    # Test 1: Last 3 days
    print("\n1️⃣  Testing: Last 3 days of history for MMSI 566093000")
    try:
        result = await client.get_vessel_history(
            IdentifierType.MMSI,
            "566093000",
            days=3
        )

        print(f"   ✓ Success!")
        if 'data' in result:
            positions = result['data']
            print(f"   ✓ Retrieved {len(positions)} position records")
            if positions:
                first = positions[0]
                print(f"   ✓ First position: {first.get('lat')}, {first.get('lon')}")
                print(f"   ✓ Timestamp: {first.get('last_position_UTC', 'N/A')}")
        else:
            print(f"   Response: {result}")
    except Exception as e:
        print(f"   ✗ Error: {e}")

    # Test 2: Date range
    print("\n2️⃣  Testing: Date range (2025-10-20 to 2025-10-24)")
    try:
        result = await client.get_vessel_history(
            IdentifierType.MMSI,
            "566093000",
            from_date="2025-10-20",
            to_date="2025-10-24"
        )

        print(f"   ✓ Success!")
        if 'data' in result:
            positions = result['data']
            print(f"   ✓ Retrieved {len(positions)} position records")
        else:
            print(f"   Response: {result}")
    except Exception as e:
        print(f"   ✗ Error: {e}")

    # Test 3: Error case - no date params
    print("\n3️⃣  Testing: Error handling (no date params)")
    try:
        result = await client.get_vessel_history(
            IdentifierType.MMSI,
            "566093000"
        )
        print(f"   ✗ Should have raised an error!")
    except ValueError as e:
        print(f"   ✓ Correctly caught error: {e}")

    await client.close()
    print("\n" + "=" * 60)
    print("✅ History API tests completed!")


if __name__ == "__main__":
    asyncio.run(test_history())
