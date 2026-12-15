from pathlib import Path

from urllib.request import Request,urlopen
from datetime import date
import json,os
def api(path,data=None):
    req=Request('https://api.github.com/'+path,data,{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'nedroe-profile','Content-Type':'application/json'})
    return json.load(urlopen(req,timeout=30))
q='{user(login:"nedroe"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
cal=api('graphql',json.dumps({'query':q}).encode())['data']['user']['contributionsCollection']['contributionCalendar']
days=sorted((d['date'],d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays'])[-30:]
assert len(days)==30
values=[v for _,v in days]
print(days[0],days[-1],sum(values))
for theme in ('day','night'):
    dark=theme=='night'
    fg,muted,bg,track=('#f4efff','#c2bcd4','#252438','#413d55') if dark else ('#28253c','#615d7a','#f6f4ff','#e5e0f5')
    colors=['#9875ee','#ff9975','#65b9bb','#b5accb']
    for kind in ["activity"]:
        out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="470" height="218" viewBox="0 0 470 218" font-family="Arial, sans-serif"><rect width="470" height="218" rx="20" fill="{bg}"/>']
        def label(x,y,s,size=16,color=fg,weight=500):
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')
        def rect(x,y,w,h,c,r=3):
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
        if kind=='activity':
            label(25,38,'GitHub Activity',22,fg,700)
            label(340,37,'Last 30 days',16,muted)
            label(25,94,sum(values),46,fg,700)
            label(35+26*len(str(sum(values))),92,'contributions',18,muted)
            for i,n in enumerate(values):
                h=5+round(66*n/max(1,max(values)))
                rect(26+i*14,173-h,10,h,track if not n else colors[int(n==max(values))])
            for x,d in [(25,days[0][0]),(388,days[-1][0])]:label(x,199,date.fromisoformat(d).strftime('%b %d'),15,muted)
        Path(f'assets/{kind}-{theme}.svg').write_text(''.join(out)+'</svg>')
