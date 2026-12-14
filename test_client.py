import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command="python", args=["server.py"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            print("TOOLS:", [t.name for t in (await s.list_tools()).tools])

            q = """SELECT rg.region_name, ROUND(SUM(o.revenue),0) AS revenue
                   FROM orders o JOIN customers c USING(customer_id)
                   JOIN regions rg USING(region_id)
                   GROUP BY 1 ORDER BY 2 DESC"""
            print((await s.call_tool("run_query", {"sql": q})).content[0].text)

            bad = await s.call_tool("run_query", {"sql": "DROP TABLE orders"})
            print("WRITE ATTEMPT BLOCKED:", bad.isError, bad.content[0].text)

asyncio.run(main())