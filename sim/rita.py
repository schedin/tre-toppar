"""Ritar histogram (HTML/SVG) från resultat.json som simulera.py skrivit."""
import json, html
d=json.load(open('resultat.json'))
NAMN={'3-dolda':'Tre toppar · dolda kort','3-oppna':'Tre toppar · öppna kort','4-dolda':'Fyra toppar · dolda kort','4-oppna':'Fyra toppar · öppna kort'}
W,H,PL,PB,PT=420,220,36,30,14; MAXL=22
def panel(k,v):
    st={int(a):b for a,b in v['streaks'].items()}; tot=sum(st.values())
    sh=[100*st.get(L,0)/tot for L in range(1,MAXL+1)]; ymax=max(sh)
    ymax=(int(ymax/10)+1)*10
    bw=(W-PL-8)/MAXL; out=[]
    for t in range(0,ymax+1,10):
        y=PT+(H-PT-PB)*(1-t/ymax)
        out.append(f'<line x1="{PL}" x2="{W-4}" y1="{y:.1f}" y2="{y:.1f}" class="g"/><text x="{PL-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{t}%</text>')
    for i,p in enumerate(sh):
        L=i+1; x=PL+i*bw+1; h=(H-PT-PB)*p/ymax; y=H-PB-h
        cls='b hi' if L>=7 else 'b'
        n=st.get(L,0)
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{max(h,0):.1f}" rx="2" class="{cls}"><title>Svit {L}: {n} st ({p:.1f} %)</title></rect>')
        if (L%2==1 and L<MAXL-1) or L==MAXL: out.append(f'<text x="{x+bw/2-1:.1f}" y="{H-PB+16}" class="ax" text-anchor="middle">{L}{"+" if L==MAXL else ""}</text>')
    x7=PL+6*bw
    out.append(f'<line x1="{x7:.1f}" x2="{x7:.1f}" y1="{PT-6}" y2="{H-PB}" class="t"/><text x="{x7+4:.1f}" y="{PT+2}" class="tl">gräns 7</text>')
    long=sum(n for L,n in st.items() if L>=7)
    return f'''<figure><figcaption><b>{NAMN[k]}</b><span>{v["n"]} givar · vinst {100*v["wins"]/v["n"]:.0f} % · {tot/v["n"]:.1f} sviter/giv · {100*long/tot:.1f} % av sviterna ≥ 7</span></figcaption>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Histogram över svitlängder, {NAMN[k]}">{"".join(out)}</svg></figure>'''
def tabell():
    rows=''
    for T in range(5,12):
        cells=''
        for k,v in d.items():
            e=[sum(s//T for s in g) for g in v['games']]; n=v['n']
            cells+=f'<td>{sum(e)/n:.2f}</td><td>{100*sum(x>0 for x in e)/n:.0f} %</td>'
        rows+=f'<tr{" class=hl" if T==7 else ""}><th>{T}</th>{cells}</tr>'
    head=''.join(f'<th colspan=2>{NAMN[k]}</th>' for k in d)
    sub='<th>snitt/giv</th><th>minst 1</th>'*len(d)
    return f'<table><thead><tr><th rowspan=2>Gräns</th>{head}</tr><tr>{sub}</tr></thead><tbody>{rows}</tbody></table>'
# Längsta svit per giv
def maxtab():
    rows=''
    for k,v in d.items():
        m=sorted(int(a) for a,c in v['maxst'].items() for _ in range(c)); n=len(m)
        rows+=f'<tr><th>{NAMN[k]}</th><td>{m[n//4]}</td><td>{m[n//2]}</td><td>{m[3*n//4]}</td><td>{m[int(n*.95)]}</td><td>{m[-1]}</td></tr>'
    return f'<table><thead><tr><th>Läge</th><th>25 %</th><th>median</th><th>75 %</th><th>95 %</th><th>max</th></tr></thead><tbody>{rows}</tbody></table>'
page=f'''<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tre toppar – svitlängder</title>
<style>
:root{{--bg:#fff;--ink:#191919;--mute:#666;--grid:#e6e6e6;--bar:#257de0;--bar2:#9cc3ef;--thr:#191919}}
@media (prefers-color-scheme:dark){{:root{{--bg:#191919;--ink:#efefef;--mute:#9c9c9c;--grid:#333;--bar:#338ced;--bar2:#2a4f78;--thr:#efefef}}}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif;max-width:960px;margin:0 auto;padding:24px}}
h1{{font-size:26px;margin:0 0 4px}} p{{color:var(--mute);margin:0 0 16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(400px,1fr));gap:18px 28px}}
figure{{margin:0}} figcaption b{{display:block}} figcaption span{{color:var(--mute);font-size:13px}}
svg{{width:100%;height:auto}} .g{{stroke:var(--grid)}} .ax{{fill:var(--mute);font-size:11px}}
.b{{fill:var(--bar2)}} .b.hi{{fill:var(--bar)}} .b:hover{{opacity:.75}}
.t{{stroke:var(--thr);stroke-dasharray:3 3}} .tl{{fill:var(--ink);font-size:11px}}
table{{border-collapse:collapse;margin:8px 0 24px;font-size:13px;width:100%}} th,td{{padding:5px 8px;border-bottom:1px solid var(--grid);text-align:right}}
thead th{{color:var(--mute);font-weight:600}} thead th:first-child{{text-align:left}} tbody th{{text-align:left}} tr.hl{{font-weight:700}}
h2{{font-size:18px;margin:28px 0 4px}}
</style></head><body>
<h1>Hur långa blir sviterna?</h1>
<p>Simulerade givar, spelade av en dator som planerar varje svit så långt den kan se (simulera.py). Staplarna visar andelen av alla sviter med en viss längd. Mörka staplar: sviter som når gränsen 7. Hovra för antal.</p>
<div class="grid">{"".join(panel(k,v) for k,v in d.items())}</div>
<h2>Shuffles per giv vid olika gränser</h2>
<p>En shuffle varje gång en svit når gränsen, dubbla gränsen osv., utan tak. ”Minst 1” = andel givar där man tjänar minst en.</p>
{tabell()}
<h2>Längsta svit per giv</h2>
{maxtab()}
</body></html>'''
open('histogram.html','w').write(page)
