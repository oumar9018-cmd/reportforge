import csv, json, os, re, statistics
from pathlib import Path

TEMPLATES = {
 "seo": {"title":"SEO Performance Report","kpis":["clicks","impressions","ctr","avg_position","conversions"],"lower_better":["avg_position","bounce_rate"]},
 "ppc": {"title":"Paid Ads Performance Report","kpis":["spend","clicks","conversions","cpa","roas"],"lower_better":["cpa","cpc"]},
 "social": {"title":"Social Media Report","kpis":["reach","engagement","followers","clicks","conversions"],"lower_better":[]},
 "ecom": {"title":"Ecommerce Performance Report","kpis":["revenue","orders","aov","conversion_rate","sessions"],"lower_better":[]},
 "general": {"title":"Monthly Performance Report","kpis":[],"lower_better":[]},
 "onepage": {"title":"One-Page Executive Summary","kpis":[],"lower_better":[]},
}

def clean_num(v):
    if v is None: return None
    if isinstance(v,(int,float)): return float(v)
    s=str(v).strip()
    if s in ("","-","—","N/A","n/a"): return None
    neg = s.startswith("(") and s.endswith(")")
    s=re.sub(r"[^0-9.\-]","",s.replace(",",""))
    if s in ("","-","."): return None
    try:
        n=float(s); return -n if neg else n
    except: return None

def norm_key(k):
    return re.sub(r"[^a-z0-9]+","_",str(k).strip().lower()).strip("_")

def ingest(path):
    p=Path(path); rows=[]
    if p.suffix.lower() in (".xlsx",".xlsm"):
        from openpyxl import load_workbook
        wb=load_workbook(p, data_only=True); ws=wb.active
        data=list(ws.iter_rows(values_only=True))
        header=[norm_key(h) for h in data[0]]
        for r in data[1:]:
            if all(v is None or str(v).strip()=="" for v in r): continue
            rows.append({header[i]:r[i] for i in range(min(len(header),len(r)))})
    else:
        text=p.read_text(encoding="utf-8-sig",errors="replace")
        # sniff delimiter
        sample=text[:2048]
        delim=max([",",";","\t","|"], key=lambda d: sample.count(d))
        rdr=csv.DictReader(text.splitlines(), delimiter=delim)
        for r in rdr:
            if all(v is None or str(v).strip()=="" for v in r.values()): continue
            rows.append({norm_key(k):v for k,v in r.items() if k})
    # coerce numeric-looking columns
    cols=list(rows[0].keys()) if rows else []
    for c in cols:
        vals=[clean_num(r.get(c)) for r in rows]
        if sum(v is not None for v in vals) >= max(1,len(rows)*0.6):
            for r,v in zip(rows,vals): r[c]=v
    return {"file":str(p),"columns":cols,"row_count":len(rows),"rows":rows}

def period_key(row):
    for k in ("month","period","date","week"):
        if k in row and row[k] not in (None,""): return str(row[k])
    return None

def compute(rows, template="general"):
    """Aggregate numeric metrics by period; MoM delta latest vs previous."""
    periods={}
    for r in rows:
        pk=period_key(r) or "all"
        periods.setdefault(pk,[]).append(r)
    keys=sorted(periods.keys())
    metrics={}
    numeric=[c for c in (rows[0].keys() if rows else []) if any(isinstance(r.get(c),(int,float)) for r in rows)]
    for m in numeric:
        series=[]
        for k in keys:
            vals=[r[m] for r in periods[k] if isinstance(r.get(m),(int,float))]
            # rates/positions average, counts sum
            if any(t in m for t in ("rate","ctr","position","aov","cpa","cpc","roas","score")):
                series.append(round(statistics.mean(vals),4) if vals else None)
            else:
                series.append(round(sum(vals),4) if vals else None)
        cur, prev = series[-1], (series[-2] if len(series)>1 else None)
        delta = None if (cur is None or not prev) else round((cur-prev)/abs(prev)*100,2)
        metrics[m]={"series":series,"current":cur,"previous":prev,"delta_pct":delta}
    anomalies=[]
    for m,d in metrics.items():
        if d["delta_pct"] is not None and abs(d["delta_pct"])>=30:
            anomalies.append({"metric":m,"delta_pct":d["delta_pct"],"note":f"{m.replace('_',' ').title()} moved {d['delta_pct']:+.1f}% vs previous period — verify tracking/campaign changes."})
        s=[x for x in d["series"] if x is not None]
        if len(s)>=4 and statistics.pstdev(s)>0:
            z=(s[-1]-statistics.mean(s))/statistics.pstdev(s)
            if abs(z)>=1.8:
                anomalies.append({"metric":m,"z":round(z,2),"note":f"{m.replace('_',' ').title()} is a statistical outlier (z={z:.2f})."})
    # derived KPIs
    def cur(m): return metrics.get(m,{}).get("current")
    derived={}
    if cur("revenue") and cur("orders"): derived["aov_derived"]=round(cur("revenue")/cur("orders"),2)
    if cur("spend") and cur("conversions"): derived["cpa_derived"]=round(cur("spend")/cur("conversions"),2)
    if cur("revenue") and cur("spend"): derived["roas_derived"]=round(cur("revenue")/cur("spend"),2)
    if cur("clicks") and cur("impressions"): derived["ctr_derived_pct"]=round(cur("clicks")/cur("impressions")*100,2)
    return {"periods":keys,"metrics":metrics,"anomalies":anomalies,"derived":derived,"template":template}

def fmt(v, metric=""):
    if v is None: return "—"
    if any(t in metric for t in ("revenue","spend","aov","cpa","cpc","sales","cost")):
        return f"${v:,.2f}" if abs(v)<10000 else f"${v:,.0f}"
    if any(t in metric for t in ("rate","ctr")): return f"{v*100:.2f}%" if abs(v)<=1 else f"{v:.2f}%"
    if abs(v)>=1000: return f"{v:,.0f}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")

# free-tier counter
def usage_path():
    try:
        d=Path.home()/".reportforge"; d.mkdir(exist_ok=True)
    except OSError:
        import tempfile; d=Path(tempfile.gettempdir())/".reportforge"; d.mkdir(exist_ok=True)
    return d/"usage.json"
def check_free_tier(license_key=None):
    import datetime
    if license_key or os.environ.get("REPORTFORGE_LICENSE"):
        return {"tier":"pro","watermark":False,"allowed":True}
    month=datetime.date.today().strftime("%Y-%m")
    p=usage_path(); data=json.loads(p.read_text()) if p.exists() else {}
    used=data.get(month,0)
    return {"tier":"free","watermark":True,"allowed":used<2,"used":used,"limit":2,"month":month}
def record_use(license_key=None):
    if license_key or os.environ.get("REPORTFORGE_LICENSE"): return
    import datetime
    month=datetime.date.today().strftime("%Y-%m"); p=usage_path()
    data=json.loads(p.read_text()) if p.exists() else {}
    data[month]=data.get(month,0)+1; p.write_text(json.dumps(data))
