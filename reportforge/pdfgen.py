from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from .core import fmt, TEMPLATES

W,H=A4
INK=HexColor("#0F172A"); MUT=HexColor("#64748B"); BG=HexColor("#F8FAFC"); LINE=HexColor("#E2E8F0")
GREEN=HexColor("#059669"); RED=HexColor("#DC2626")

def hexcol(s, default="#6D28D9"):
    try: return HexColor(s if s.startswith("#") else "#"+s)
    except: return HexColor(default)

def wrap(c,text,x,y,w,font="Helvetica",size=10.5,leading=15,color=INK):
    c.setFont(font,size); c.setFillColor(color)
    for line in simpleSplit(str(text),font,size,w):
        c.drawString(x,y,line); y-=leading
    return y

def footer(c,brand,watermark,page):
    c.setFont("Helvetica",8); c.setFillColor(MUT)
    c.drawString(18*mm,12*mm,brand)
    c.drawRightString(W-18*mm,12*mm,f"Page {page}")
    if watermark:
        c.saveState(); c.setFillColor(HexColor("#CBD5E1")); c.setFont("Helvetica-Bold",34)
        c.translate(W/2,H/2); c.rotate(32); c.drawCentredString(0,0,"ReportForge Free")
        c.restoreState()

def make_pdf(out, data, brand, insights=None, notes=""):
    accent=hexcol(brand.get("color","#6D28D9"))
    agency=brand.get("agency","Your Agency"); client=brand.get("client","Client")
    tpl=TEMPLATES.get(data["template"],TEMPLATES["general"])
    metrics=data["metrics"]; periods=data["periods"]
    # order: template KPIs first
    order=[m for m in tpl["kpis"] if m in metrics]+[m for m in metrics if m not in tpl["kpis"]]
    c=canvas.Canvas(str(out),pagesize=A4)
    # COVER
    c.setFillColor(INK); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(accent); c.rect(0,H-14*mm,W,14*mm,fill=1,stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold",13); c.drawString(18*mm,H-9.5*mm,agency.upper())
    c.setFont("Helvetica",10); c.drawRightString(W-18*mm,H-9.5*mm,"White-label client report")
    y=H-62*mm
    c.setFont("Helvetica-Bold",34)
    for line in simpleSplit(tpl["title"],"Helvetica-Bold",34,W-36*mm):
        c.drawString(18*mm,y,line); y-=13*mm
    c.setFillColor(accent); c.rect(18*mm,y+4*mm,26*mm,1.6*mm,fill=1,stroke=0)
    y-=8*mm; c.setFillColor(white); c.setFont("Helvetica",16); c.drawString(18*mm,y,f"Prepared for {client}")
    y-=9*mm; c.setFillColor(HexColor("#CBD5E1")); c.setFont("Helvetica",12)
    c.drawString(18*mm,y,f"Period: {periods[-1] if periods else ''}" + (f"  ·  compared with {periods[-2]}" if len(periods)>1 else ""))
    # cover KPI strip
    y-=34*mm
    for i,m in enumerate(order[:3]):
        x=18*mm+i*58*mm
        c.setFillColor(HexColor("#1E293B")); c.roundRect(x,y-26*mm,52*mm,30*mm,3*mm,fill=1,stroke=0)
        c.setFillColor(HexColor("#94A3B8")); c.setFont("Helvetica-Bold",8.5)
        c.drawString(x+5*mm,y-2*mm,m.replace("_"," ").upper()[:22])
        c.setFillColor(white); c.setFont("Helvetica-Bold",19)
        c.drawString(x+5*mm,y-11*mm,fmt(metrics[m]["current"],m))
        d=metrics[m]["delta_pct"]
        if d is not None:
            good = (d<0) if m in tpl["lower_better"] else (d>0)
            c.setFillColor(HexColor("#34D399") if good else HexColor("#F87171"))
            c.setFont("Helvetica-Bold",10.5); c.drawString(x+5*mm,y-19*mm,f"{'+' if d>0 else '-'} {abs(d):.1f}% vs prev")
    c.setFillColor(HexColor("#94A3B8")); c.setFont("Helvetica",9)
    c.drawString(18*mm,16*mm,f"Prepared by {agency} · Source data in appendix · Numbers computed deterministically from your export")
    if brand.get("watermark"):
        c.setFillColor(HexColor("#475569")); c.setFont("Helvetica-Bold",11)
        c.drawRightString(W-18*mm,16*mm,"ReportForge Free")
    c.showPage(); page=2
    # PAGE 2 KPI cards + chart
    c.setFillColor(BG); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(INK); c.setFont("Helvetica-Bold",20); c.drawString(18*mm,H-20*mm,"Performance at a glance")
    c.setFillColor(MUT); c.setFont("Helvetica",10.5)
    c.drawString(18*mm,H-27*mm,f"{client} · {periods[-1] if periods else ''} vs {periods[-2] if len(periods)>1 else '—'}")
    y=H-38*mm
    for i,m in enumerate(order[:6]):
        x=18*mm+(i%3)*58*mm; yy=y-(i//3)*34*mm
        c.setFillColor(white); c.roundRect(x,yy-28*mm,52*mm,28*mm,3*mm,fill=1,stroke=0)
        c.setStrokeColor(LINE); c.roundRect(x,yy-28*mm,52*mm,28*mm,3*mm,fill=0,stroke=1)
        c.setFillColor(accent); c.rect(x,yy-1.6*mm,52*mm,1.6*mm,fill=1,stroke=0)
        c.setFillColor(MUT); c.setFont("Helvetica-Bold",8)
        c.drawString(x+4*mm,yy-7*mm,m.replace("_"," ").upper()[:24])
        c.setFillColor(INK); c.setFont("Helvetica-Bold",16.5)
        c.drawString(x+4*mm,yy-15*mm,fmt(metrics[m]["current"],m))
        d=metrics[m]["delta_pct"]
        if d is not None:
            good=(d<0) if m in tpl["lower_better"] else (d>0)
            c.setFillColor(GREEN if good else RED); c.setFont("Helvetica-Bold",9.5)
            c.drawString(x+4*mm,yy-22*mm,f"{'+' if d>0 else '-'} {abs(d):.1f}%  (prev {fmt(metrics[m]['previous'],m)})")
    # chart: first metric series
    if order and len(periods)>=2:
        m=order[0]; series=[v or 0 for v in metrics[m]["series"]]
        top=y-78*mm
        c.setFillColor(INK); c.setFont("Helvetica-Bold",13)
        c.drawString(18*mm,top,f"{m.replace('_',' ').title()} trend")
        mx=max(series) or 1; bw=min(26*mm,(W-36*mm)/max(len(series),1)-6*mm)
        base=top-52*mm
        c.setStrokeColor(LINE); c.line(18*mm,base,W-18*mm,base)
        for i,(p,v) in enumerate(zip(periods,series)):
            x=20*mm+i*((W-40*mm)/max(len(series),1)); bh=(v/mx)*42*mm
            c.setFillColor(accent if i==len(series)-1 else HexColor("#C4B5FD"))
            c.roundRect(x,base,bw,bh,1.2*mm,fill=1,stroke=0)
            c.setFillColor(INK); c.setFont("Helvetica-Bold",8.5)
            c.drawCentredString(x+bw/2,base+bh+3*mm,fmt(v,m))
            c.setFillColor(MUT); c.setFont("Helvetica",8)
            c.drawCentredString(x+bw/2,base-5*mm,str(p)[:10])
    footer(c,agency,brand.get("watermark"),page); c.showPage(); page+=1
    if data["template"]=="onepage":
        c.save(); return out
    # PAGE 3 insights + anomalies + table
    c.setFillColor(white); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(INK); c.setFont("Helvetica-Bold",20); c.drawString(18*mm,H-20*mm,"What changed & why it matters")
    y=H-32*mm
    bullets=insights or []
    if not bullets:
        for m in order[:4]:
            d=metrics[m]["delta_pct"]
            if d is not None:
                bullets.append(f"{m.replace('_',' ').title()} is {fmt(metrics[m]['current'],m)}, {abs(d):.1f}% {'up' if d>0 else 'down'} from {fmt(metrics[m]['previous'],m)} last period.")
    for b in bullets[:6]:
        c.setFillColor(accent); c.circle(20*mm,y+1.2*mm,1.4*mm,fill=1,stroke=0)
        y=wrap(c,b,25*mm,y,W-43*mm,size=11,leading=15.5)-3*mm
    if notes:
        y-=2*mm; c.setFillColor(INK); c.setFont("Helvetica-Bold",12); c.drawString(18*mm,y,"Notes"); y-=6*mm
        y=wrap(c,notes,18*mm,y,W-36*mm,size=10.5,color=MUT)-4*mm
    if data["anomalies"]:
        y-=2*mm; c.setFillColor(HexColor("#FFFBEB")); c.roundRect(18*mm,y-8*mm-9*mm*min(len(data["anomalies"]),4),W-36*mm,12*mm+9*mm*min(len(data["anomalies"]),4),3*mm,fill=1,stroke=0)
        c.setFillColor(HexColor("#92400E")); c.setFont("Helvetica-Bold",11.5); c.drawString(23*mm,y,"!  Anomalies to verify"); y-=7*mm
        for a in data["anomalies"][:4]:
            y=wrap(c,"•  "+a["note"],23*mm,y,W-46*mm,size=10,leading=13.5,color=HexColor("#92400E"))
        y-=8*mm
    # table
    y-=4*mm; c.setFillColor(INK); c.setFont("Helvetica-Bold",13); c.drawString(18*mm,y,"All metrics"); y-=8*mm
    cols=[18*mm,78*mm,118*mm,152*mm]
    c.setFillColor(INK); c.roundRect(18*mm,y-2*mm,W-36*mm,9*mm,1.5*mm,fill=1,stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold",9)
    for x,t in zip(cols,["Metric","Current","Previous","Change"]): c.drawString(x+2*mm,y+1*mm,t)
    y-=9*mm
    for i,m in enumerate(order[:12]):
        if i%2==0:
            c.setFillColor(BG); c.rect(18*mm,y-2.2*mm,W-36*mm,8.5*mm,fill=1,stroke=0)
        c.setFillColor(INK); c.setFont("Helvetica",9.5)
        c.drawString(cols[0]+2*mm,y,m.replace("_"," ").title()[:30])
        c.drawString(cols[1]+2*mm,y,fmt(metrics[m]["current"],m))
        c.drawString(cols[2]+2*mm,y,fmt(metrics[m]["previous"],m))
        d=metrics[m]["delta_pct"]
        if d is not None:
            good=(d<0) if m in tpl["lower_better"] else (d>0)
            c.setFillColor(GREEN if good else RED); c.setFont("Helvetica-Bold",9.5)
            c.drawString(cols[3]+2*mm,y,f"{d:+.1f}%")
        y-=8.5*mm
    footer(c,agency,brand.get("watermark"),page); c.showPage(); page+=1
    # APPENDIX
    c.setFillColor(BG); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(INK); c.setFont("Helvetica-Bold",18); c.drawString(18*mm,H-20*mm,"Appendix — source & method")
    y=H-32*mm
    lines=[
      f"Source file: {brand.get('source','export provided by agency')}",
      f"Rows ingested: {brand.get('rows','—')} · Periods: {', '.join(map(str,periods))}",
      "Method: totals are summed per period; rates, positions and unit costs are averaged.",
      "Month-on-month change = (current − previous) / |previous| × 100.",
      "Anomalies flag >=30% moves and statistical outliers (z >= 1.8) for human verification.",
      "No data left this computer. Report generated locally by ReportForge MCP.",
    ]
    if data["derived"]:
        lines.append("Derived KPIs: "+", ".join(f"{k} = {v}" for k,v in data["derived"].items()))
    for ln in lines:
        y=wrap(c,"•  "+ln,18*mm,y,W-36*mm,size=10.5,leading=15,color=MUT)-2.5*mm
    footer(c,agency,brand.get("watermark"),page); c.showPage()
    c.save(); return out
