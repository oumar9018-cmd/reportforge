import sys, json, subprocess, asyncio
sys.path.insert(0,'.')
from pathlib import Path

# 1. MCP protocol end-to-end via stdio client
async def main():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]
            print("TOOLS:", tools)
            assert set(tools) == {"list_templates","ingest_file","compute_kpis","generate_report"}
            r = await s.call_tool("ingest_file", {"path":"samples/messy-client-export.csv"})
            ing = json.loads(r.content[0].text); print("INGEST rows:", ing["row_count"], ing["columns"])
            assert ing["row_count"] == 4
            r = await s.call_tool("compute_kpis", {"path":"samples/messy-client-export.csv","template":"seo"})
            k = json.loads(r.content[0].text)
            assert k["metrics"]["clicks"]["current"] == 19840.0
            assert k["metrics"]["revenue"]["current"] == 31860.0
            assert abs(k["metrics"]["clicks"]["delta_pct"] - 49.62) < 0.01
            print("KPI clicks delta:", k["metrics"]["clicks"]["delta_pct"], "anomalies:", len(k["anomalies"]))
            r = await s.call_tool("generate_report", {
                "path":"samples/messy-client-export.csv","agency":"Northbeam Growth",
                "client":"Acme Outdoors","template":"seo","color":"#6D28D9",
                "insights":["Organic clicks jumped 49.6% to 19,840 as average position improved from 8.1 to 6.8.",
                            "Conversions rose 50.1% to 512 and revenue grew 58.4% to $31,860 — December was the strongest month in the period.",
                            "CTR recovered to 3.24% after November's dip, showing the new title tags are working."],
                "notes":"December seasonality helped; January plan focuses on keeping top-5 rankings.",
                "output_dir":"output","license_key":"TEST-PRO"})
            g = json.loads(r.content[0].text); print("GENERATED:", g["pdf"], g["pptx"], g["tier"])
            assert Path(g["pdf"]).stat().st_size > 5000
            assert Path(g["pptx"]).stat().st_size > 5000
            # free tier watermark path
            r = await s.call_tool("generate_report", {
                "path":"samples/messy-client-export.csv","agency":"Free Agency",
                "client":"Free Client","template":"onepage","output_dir":"output"})
            g2 = json.loads(r.content[0].text); print("FREE TIER:", g2["tier"])
            assert g2["tier"]["watermark"] is True
    # 2. files open + numbers inside
    from pptx import Presentation
    prs = Presentation("output/acme-outdoors-seo-report.pptx")
    txt = " ".join(sh.text for sl in prs.slides for sh in sl.shapes if hasattr(sh,"text"))
    assert "19,840" in txt and "Acme Outdoors" in txt
    print("PPTX slides:", len(prs.slides.__iter__.__self__._sldIdLst), "numbers OK")
    print("ALL TESTS PASS")
asyncio.run(main())
