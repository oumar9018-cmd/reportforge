from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from .core import fmt, TEMPLATES

def rgb(s):
    s=s.lstrip("#"); return RGBColor(int(s[0:2],16),int(s[2:4],16),int(s[4:6],16))
INK=rgb("0F172A"); WHITE=rgb("FFFFFF"); MUT=rgb("64748B"); GREEN=rgb("059669"); RED=rgb("DC2626"); LIGHT=rgb("F1F5F9")

def box(slide,x,y,w,h,fill=None):
    from pptx.enum.shapes import MSO_SHAPE
    sh=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    sh.line.fill.background()
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb=fill
    else: sh.fill.background()
    return sh
def text(slide,x,y,w,h,s,size=18,bold=False,color=INK,align=PP_ALIGN.LEFT):
    tx=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=tx.text_frame; tf.word_wrap=True
    p=tf.paragraphs[0]; p.text=str(s); p.font.size=Pt(size); p.font.bold=bold
    p.font.color.rgb=color; p.font.name="Calibri"; p.alignment=align
    return tx

def make_pptx(out,data,brand,insights=None,notes=""):
    accent=rgb(brand.get("color","#6D28D9").lstrip("#"))
    agency=brand.get("agency","Your Agency"); client=brand.get("client","Client")
    tpl=TEMPLATES.get(data["template"],TEMPLATES["general"])
    metrics=data["metrics"]; periods=data["periods"]
    order=[m for m in tpl["kpis"] if m in metrics]+[m for m in metrics if m not in tpl["kpis"]]
    prs=Presentation(); prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
    blank=prs.slide_layouts[6]
    # cover
    s=prs.slides.add_slide(blank); box(s,0,0,13.33,7.5,INK); box(s,0,0,13.33,0.55,accent)
    text(s,0.7,0.12,8,0.4,agency.upper(),13,True,WHITE)
    text(s,0.7,1.5,11,1.6,tpl["title"],40,True,WHITE)
    text(s,0.7,3.1,11,0.6,f"Prepared for {client}  ·  {periods[-1] if periods else ''}",18,False,rgb("CBD5E1"))
    for i,m in enumerate(order[:3]):
        x=0.7+i*4.1; box(s,x,4.4,3.7,1.9,rgb("1E293B"))
        text(s,x+0.3,4.6,3.1,0.4,m.replace("_"," ").upper(),11,True,rgb("94A3B8"))
        text(s,x+0.3,5.0,3.1,0.7,fmt(metrics[m]["current"],m),30,True,WHITE)
        d=metrics[m]["delta_pct"]
        if d is not None:
            good=(d<0) if m in tpl["lower_better"] else (d>0)
            text(s,x+0.3,5.75,3.1,0.4,f"{'▲' if d>0 else '▼'} {abs(d):.1f}% vs prev",14,True,rgb("34D399") if good else rgb("F87171"))
    if brand.get("watermark"): text(s,10.3,7.0,2.6,0.3,"ReportForge Free",11,True,rgb("94A3B8"),PP_ALIGN.RIGHT)
    # KPI slide
    s=prs.slides.add_slide(blank); box(s,0,0,13.33,7.5,rgb("F8FAFC"))
    text(s,0.7,0.4,11,0.7,"Performance at a glance",30,True,INK)
    for i,m in enumerate(order[:6]):
        x=0.7+(i%3)*4.1; y=1.5+(i//3)*2.5
        box(s,x,y,3.7,2.1,WHITE); box(s,x,y,3.7,0.09,accent)
        text(s,x+0.3,y+0.25,3.1,0.4,m.replace("_"," ").upper(),11,True,MUT)
        text(s,x+0.3,y+0.7,3.1,0.7,fmt(metrics[m]["current"],m),28,True,INK)
        d=metrics[m]["delta_pct"]
        if d is not None:
            good=(d<0) if m in tpl["lower_better"] else (d>0)
            text(s,x+0.3,y+1.45,3.2,0.4,f"{'▲' if d>0 else '▼'} {abs(d):.1f}%  (prev {fmt(metrics[m]['previous'],m)})",13,True,GREEN if good else RED)
    # insights
    s=prs.slides.add_slide(blank)
    text(s,0.7,0.4,11,0.7,"What changed & why it matters",30,True,INK)
    bullets=insights or [f"{m.replace('_',' ').title()}: {fmt(metrics[m]['current'],m)} ({metrics[m]['delta_pct']:+.1f}% vs prev)" for m in order[:5] if metrics[m]["delta_pct"] is not None]
    y=1.5
    for b in bullets[:6]:
        text(s,0.9,y,11.5,0.8,"•  "+str(b),17,False,INK); y+=0.85
    if data["anomalies"]:
        text(s,0.9,y+0.2,11.5,0.5,"⚠ Anomalies to verify",16,True,rgb("92400E")); y+=0.75
        for a in data["anomalies"][:3]:
            text(s,0.9,y,11.5,0.6,"•  "+a["note"],14,False,rgb("92400E")); y+=0.65
    # table slide
    s=prs.slides.add_slide(blank)
    text(s,0.7,0.4,11,0.7,"All metrics",30,True,INK)
    rows=min(len(order),10)+1
    tbl=s.shapes.add_table(rows,4,Inches(0.7),Inches(1.4),Inches(11.9),Inches(0.45*rows)).table
    for j,h in enumerate(["Metric","Current","Previous","Change"]):
        c=tbl.cell(0,j); c.text=h
        for p in c.text_frame.paragraphs: p.font.bold=True; p.font.color.rgb=WHITE; p.font.size=Pt(13)
        c.fill.solid(); c.fill.fore_color.rgb=INK
    for i,m in enumerate(order[:10],1):
        vals=[m.replace("_"," ").title(),fmt(metrics[m]["current"],m),fmt(metrics[m]["previous"],m),
              f"{metrics[m]['delta_pct']:+.1f}%" if metrics[m]["delta_pct"] is not None else "—"]
        for j,v in enumerate(vals):
            c=tbl.cell(i,j); c.text=v
            for p in c.text_frame.paragraphs: p.font.size=Pt(13); p.font.name="Calibri"
    # appendix
    s=prs.slides.add_slide(blank); box(s,0,0,13.33,7.5,LIGHT)
    text(s,0.7,0.4,11,0.7,"Appendix — source & method",28,True,INK)
    lines=[f"Source: {brand.get('source','agency export')} · Rows: {brand.get('rows','—')}",
           f"Periods: {', '.join(map(str,periods))}",
           "Totals summed per period; rates/positions averaged. MoM = (current−previous)/|previous|×100.",
           "Generated locally by ReportForge MCP — no client data left this computer."]
    y=1.6
    for ln in lines:
        text(s,0.9,y,11.5,0.6,"•  "+ln,16,False,MUT); y+=0.8
    prs.save(str(out)); return out
