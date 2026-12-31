#!/usr/bin/env python3
"""ReportForge MCP — local stdio server. Client data never leaves this machine."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from mcp.server.fastmcp import FastMCP
from reportforge.core import ingest, compute, check_free_tier, record_use, TEMPLATES
from reportforge.pdfgen import make_pdf
from reportforge.pptxgen import make_pptx

mcp = FastMCP("reportforge")

@mcp.tool()
def list_templates() -> str:
    """List report templates: seo, ppc, social, ecom, general, onepage."""
    return json.dumps({k: v["title"] for k, v in TEMPLATES.items()}, indent=2)

@mcp.tool()
def ingest_file(path: str) -> str:
    """Ingest a messy CSV/XLSX export. Returns columns, row count and a preview.
    Handles currency symbols, commas, % signs, blank rows, ; or tab delimiters."""
    d = ingest(path)
    return json.dumps({"file": d["file"], "columns": d["columns"],
                       "row_count": d["row_count"], "preview": d["rows"][:5]},
                      indent=2, default=str)

@mcp.tool()
def compute_kpis(path: str, template: str = "general") -> str:
    """Deterministically compute per-period KPIs, MoM deltas, derived KPIs and
    anomaly flags from a CSV/XLSX with a month/period/date column."""
    d = ingest(path)
    return json.dumps(compute(d["rows"], template), indent=2, default=str)

@mcp.tool()
def generate_report(path: str, agency: str, client: str, template: str = "general",
                    color: str = "#6D28D9", insights: list = None, notes: str = "",
                    output_dir: str = "output", license_key: str = "") -> str:
    """Generate a designed white-label client report PDF + editable PPTX from a
    messy CSV/XLSX export. insights: optional bullet strings written by the AI
    from compute_kpis output (numbers must come from compute_kpis, never invented).
    Free tier: 2 reports/month with watermark. Pro license removes both."""
    tier = check_free_tier(license_key or None)
    if not tier["allowed"]:
        return json.dumps({"error": "Free limit reached (2 reports/month). "
                           "Upgrade to ReportForge Pro lifetime to continue.", **tier})
    d = ingest(path)
    data = compute(d["rows"], template)
    brand = {"agency": agency, "client": client, "color": color,
             "watermark": tier["watermark"], "source": Path(path).name,
             "rows": d["row_count"]}
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    stem = f"{client.replace(' ','-').lower()}-{template}-report"
    pdf = make_pdf(out / f"{stem}.pdf", data, brand, insights, notes)
    pptx = make_pptx(out / f"{stem}.pptx", data, brand, insights, notes)
    record_use(license_key or None)
    return json.dumps({"pdf": str(pdf), "pptx": str(pptx), "tier": tier,
                       "periods": data["periods"], "anomalies": data["anomalies"],
                       "metrics": {k: {"current": v["current"], "delta_pct": v["delta_pct"]}
                                   for k, v in data["metrics"].items()}}, indent=2, default=str)

if __name__ == "__main__":
    mcp.run()
