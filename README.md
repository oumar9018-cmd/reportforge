# ReportForge MCP

**Messy export in. Client-ready report out.**
Local MCP server that turns agency/freelancer CSV/XLSX exports into designed
white-label client report **PDF + editable PPTX** — inside Claude/ChatGPT.
Unlimited clients. No connectors, no OAuth, no hosting, no inference bill
(the buyer's AI plan does the writing; ReportForge does deterministic maths + design).

Pricing: **$49 lifetime first 50** → $79 → $99 · India **₹3,499**.
Free tier: 2 reports/month with watermark.
Competitors: AgencyAnalytics ~$20/client/mo · Whatagraph ~$229/mo.

## Tools
| Tool | What it does |
|---|---|
| `list_templates` | seo, ppc, social, ecom, general, onepage |
| `ingest_file(path)` | Cleans messy CSV/XLSX (currency, commas, %, blank rows, ;/tab) |
| `compute_kpis(path, template)` | Per-period KPIs, MoM deltas, derived KPIs (AOV/CPA/ROAS/CTR), anomaly flags (≥30% moves, z≥1.8) |
| `generate_report(path, agency, client, template, color, insights, notes, output_dir, license_key)` | Designed PDF + PPTX, brand kit, source appendix, free-tier watermark/counter |

Numbers are always computed by code from the file — the AI only writes
insight sentences from `compute_kpis` output.

## Install (Claude Desktop / Claude Code)
```bash
git clone https://github.com/oumar9018-cmd/reportforge.git && cd reportforge
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```
Claude Desktop → Settings → Developer → Edit Config (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "reportforge": {
      "command": "/absolute/path/reportforge/.venv/bin/python",
      "args": ["/absolute/path/reportforge/server.py"],
      "env": { "REPORTFORGE_LICENSE": "your-license-key" }
    }
  }
}
```
Claude Code: `claude mcp add reportforge -- /absolute/path/reportforge/.venv/bin/python /absolute/path/reportforge/server.py`

Then ask: *"Use ReportForge to make an SEO report for Acme from
samples/messy-client-export.csv, agency Northbeam Growth, colour #6D28D9."*

## Sample
Landing / live demo: https://oumar9018-cmd.github.io/TelePop/reportforge.html
`samples/messy-client-export.csv` → generated report PDF + PPTX
(4 periods, currency/commas/%/blank row cleaned; clicks 19,840 +49.6%,
revenue $31,860 +58.4% — verified against input).
Run `generate_report` on the sample to reproduce it locally in seconds.

## Pricing
Free: 2 reports/month with watermark.
**Pro: $49 lifetime (first 50 agencies) → $79 → $99 · India ₹3,499.**
Unlimited clients and reports, all 6 templates, white-label, no watermark.
Checkout link is added to the landing page at launch (Dodo Payments).

## FAQ
**Does my client data get uploaded?** No — local MCP server, files stay on your computer.
**Which exports work?** Any CSV/XLSX with a period column and numeric metrics
(Search Console, GA4, Meta/Google Ads, Shopify, your own sheet).
**Can the AI invent numbers?** No — KPIs/deltas are computed by code; AI only writes insights.
**What do I need?** Python 3.10+ and Claude Desktop / Claude Code (or any MCP client).
**Refunds?** 14-day refund policy at launch.

## Tests
```bash
.venv/bin/python tests/test_e2e.py   # MCP protocol end-to-end, numbers asserted
```

## Launch
See [LAUNCH.md](LAUNCH.md) — Dodo Payments steps, MCP Registry `server.json`,
PulseMCP/Glama fields, demo GIF/script, full checklist.
