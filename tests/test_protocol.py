"""Exercise the actual SDK stdio interface without network access."""
import os
import sys
import unittest
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class ProtocolTest(unittest.IsolatedAsyncioTestCase):
    async def test_actual_stdio(self):
        env={"PYTHONPATH":str(Path(__file__).resolve().parents[1]/"src"),
             "PYTHONDONTWRITEBYTECODE":"1",
             "SALZBURG_API_KEY":"","SALZBURG_CUSTOMER":"","SALZBURG_METER":""}
        params=StdioServerParameters(command=sys.executable,args=["-m","salzburgnetz_mcp.server"],env=env)
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as client:
                await client.initialize()
                tools=await client.list_tools()
                self.assertEqual({t.name for t in tools.tools},{"meter_status","daily_usage","day_readings","period_summary"})
                status=await client.call_tool("meter_status",{})
                self.assertFalse(status.isError)
                invalid=await client.call_tool("daily_usage",{"start":"2025-01-01","end":"2025-01-02"})
                self.assertTrue(invalid.isError)
