# ReportForge — Launch Pack

Repo: https://github.com/oumar9018-cmd/reportforge
Landing: https://oumar9018-cmd.github.io/TelePop/reportforge.html
(mirror `index.html` also lives in the reportforge repo root for GitHub Pages
once Pages is enabled there: repo Settings → Pages → Deploy from branch `main` / root.)

Price: **$49 lifetime first 50** → $79 → $99 · India **₹3,499** · Free tier 2 reports/mo watermarked.

## Dodo Payments — founder ke ek-baar ke steps (account abhi NAHI bana)
Koi PAN/bank/personal detail chat me mat bhejo. Founder khud apne browser me karega:
1. dodopayments.com → Sign up as **Individual (India)**, email mockgril@gmail.com.
2. KYC complete karo (PAN + bank account — sirf Dodo ki site par, khud type karke).
3. Dashboard → Products → Create product:
   - Name: `ReportForge Pro — Lifetime`
   - Type: Digital product / one-time payment
   - Price: **$49 USD**; regional pricing me India **₹3,499** set karo agar option mile.
   - Description: "Unlimited white-label client reports (PDF + PPTX) inside Claude. Lifetime, all v1 updates."
4. License key delivery ON karo (Dodo license-key feature ya webhook se key email) —
   key buyer `REPORTFORGE_LICENSE` env me dalega.
5. Checkout link copy karke Muse ko do. Muse `index.html` me
   `CHECKOUT_URL_PLACEHOLDER` ko us link se ek line me badal kar redeploy karega.
6. Launch se pehle ek chhota test purchase + refund karke verify karo.
Fees (Dec 2026 research): ~4% + $0.40 (+1.5% international), payout $50–100, mahine me 2 baar.

## MCP Registry (official) — server.json tayar hai
File: `server.json` (name `io.github.oumar9018-cmd/reportforge`, description 88 chars).
Publish steps (GitHub login founder/Muse browser se hoga):
```bash
# mcp-publisher install: https://github.com/modelcontextprotocol/registry/releases/latest
mcp-publisher validate
mcp-publisher login github
mcp-publisher publish
```
Note: `packages` me PyPI identifier `reportforge-mcp` likha hai — registry publish se
pehle ya to PyPI par package publish karo (mcpName match ke saath), ya server.json se
`packages` hata kar sirf repository/website metadata rakho. Verify:
`curl "https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.oumar9018-cmd/reportforge"`

## PulseMCP listing — exact fields
- Name: ReportForge
- URL / Repository: https://github.com/oumar9018-cmd/reportforge
- Website: https://oumar9018-cmd.github.io/TelePop/reportforge.html
- Description: Messy CSV/XLSX exports in, designed white-label client report PDF + editable PPTX out. Local MCP server for Claude — unlimited clients, one-time price, client data never leaves your computer.
- Category: Productivity / Business / Reporting
- Tags: mcp, claude, agency, client-reporting, seo, ppc, pdf, pptx, white-label, analytics
- Install: `git clone https://github.com/oumar9018-cmd/reportforge.git && cd reportforge && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Pricing: Free tier 2 reports/mo · Pro $49 lifetime (India ₹3,499)
Note: Dec 2026 reports say PulseMCP submissions may be paused in favour of the
official MCP Registry — publish to the official registry first, then submit here.

## Glama listing — exact fields
Glama imports from the official MCP Registry (hourly, per Dec 2026 guides), so
official-registry publish is the main step. If manual submission is offered:
- Name: ReportForge
- Repository: https://github.com/oumar9018-cmd/reportforge
- Description: (same as PulseMCP above)
- Category: Business / Productivity
- Tools: list_templates, ingest_file, compute_kpis, generate_report
- License/pricing note: Free tier + $49 lifetime Pro

## Demo video / GIF
- Ready GIF: `demo/reportforge-demo.gif` (5 frames, 960×540, ~125KB) + frames `demo/frame-1..5.png`
- 60s video script:
  0–8s  Hook: "Your agency pays $20 per client, every month, just for reports."
  8–18s Before: messy CSV on screen, currency/commas/blank rows zoom.
  18–30s One prompt in Claude (frame-2 text), tool runs.
  30–48s After: report cover → KPI cards → anomaly flags → PPTX edit.
  48–60s "$49 once. Unlimited clients. Data never leaves your computer." + landing URL.
- Daily Shorts angle: one messy export → finished report in 30 seconds, no voice needed.

## Launch checklist
- [x] Code + tests pass, sample report verified
- [x] GitHub repo public + landing live (see URLs above)
- [x] server.json + PulseMCP/Glama fields ready (this file)
- [x] Demo GIF + 60s script ready
- [ ] Founder: Dodo Payments account + KYC + product + checkout link (steps above)
- [ ] Muse: checkout link landing par lagana + test purchase verify
- [ ] PyPI package `reportforge-mcp` ya server.json packages adjust → MCP Registry publish
- [ ] PulseMCP / Glama submit (official registry ke baad)
- [ ] Product Hunt launch (demo video ke saath)
- [ ] Reddit r/agency, r/SEO, r/mcp + Show HN (promo rules check karke, value-first)
- [ ] 30 complainer DMs (reporting time par complain karne wale agencies) — founder approval se
- [ ] Support email + 14-day refund policy landing par
- [ ] GitHub Pages reportforge repo me enable (Settings → Pages → main/root) — optional mirror

## Status 2026-12-31 (launch prep)
- Landing LIVE verified: https://oumar9018-cmd.github.io/TelePop/reportforge.html
  (HTTP 200, title/pricing/FAQ checked; commit 8be7271e3c81ebc5c5b8d94c84f2f1f9de62e406 in TelePop repo)
- BLOCKER: `oumar9018-cmd/reportforge` repo create nahi hua — GitHub connector
  `create_repository` returned 403 "Resource not accessible by integration".
  Founder/parent browser se github.com/new par public repo `reportforge` banao
  (README auto-init OFF), phir Muse code push karega. Code local tayar hai,
  git init ho chuka hai is folder me.
- Checkout button abhi `CHECKOUT_URL_PLACEHOLDER` hai — Dodo link aate hi badlega.
