"""Draw public GitHub activity with the runner's repository-scoped token."""
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

QUERY = """{
  user(login:"Zixuan-Ding") {
    repositories(privacy:PUBLIC,ownerAffiliations:[OWNER]) { totalCount }
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
user = json.loads(subprocess.check_output(
    ["gh", "api", "graphql", "-f", "query=" + QUERY]))["data"]["user"]
weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
days = {date.fromisoformat(d["date"]): d["contributionCount"]
        for w in weeks for d in w["contributionDays"]}
end = max(days)
start = end - timedelta(days=364)
assert all(start + timedelta(days=i) in days for i in range(365))
origin = start - timedelta(days=(start.weekday()+1)%7)
values = [days[start + timedelta(days=i)] for i in range(365)]
streak = longest = 0
for n in values:
    streak = streak + 1 if n else 0
    longest = max(longest, streak)
stats = [(sum(values), "Contributions"), (sum(n>0 for n in values), "Active days"),
         (longest, "Longest streak (days)"), (user["repositories"]["totalCount"], "Public repos")]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="396" viewBox="0 0 1060 396">
<title>GitHub contributions over 365 days</title>
<style>
text{font-family:Verdana,Arial,sans-serif;fill:#e7defb;font-size:17px}
.num{font:bold 36px monospace;fill:white}
@keyframes scan{ROUTE}
@keyframes collect{0%,100%{opacity:0}0.4%{opacity:1}1.1%{opacity:0}}
@keyframes bounce{50%{transform:translateY(-6px)}}
@media (prefers-reduced-motion:no-preference){
.runner{animation:scan 24s linear infinite}
.spark{animation:collect 24s linear infinite}
.sprite{animation:bounce .8s steps(3) infinite alternate}}
</style>''']
def box(x,y,w,h,color,r=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')

def label(x,y,text,cls=""):
    svg.append(f'<text x="{x}" y="{y}" class="{cls}">{text}</text>')

for i,(value,name) in enumerate(stats):
    x = 268*i
    box(x,0,256,108,"#19122f",14)
    color = ["#b689ff","#55e5df","#fa94cf","#ffc574"][i]
    for j,width in enumerate([6,14,22,14,6]):
        box(x+215-width/2,22+j*4,width,4,color)
    label(x+22,51,value,"num")
    label(x+22,83,name)
box(0,120,1060,276,"#140e26",14)
label(26,155,"LAST 365 DAYS")
label(758,155,f"{start:%d %b %Y}  –  {end:%d %b %Y}")
colors=["#302449","#6344a0","#955cde","#cb8aff","#60f1de"]
route = [(0, 0)]
last=-60
for i,n in enumerate(values):
    day = start + timedelta(days=i)
    week,row=divmod((day-origin).days,7)
    x=74+18*week
    if day.day==1 and x-last>47 and x<995:
        label(x,222,day.strftime("%b"))
        last=x
    if n:
        route.append((week*18, row*18))
    box(x,236+row*18,15,15,colors[sum(n>=v for v in [1,3,6,9])],3)
for row,name in [(1,"Mon"),(3,"Wed"),(5,"Fri")]:
    label(21,249+row*18,name)
for i,color in enumerate(colors):
    box(733+i*52,371,12,12,color,2)
    label(749+i*52,383,["0","1","3","6","9+"][i])
route.append((936,108))
frames = []
for i,(x,y) in enumerate(route):
    percent = 100 * (0.7*x/936 + 0.3*i/(len(route)-1))
    if 0 < i < len(route)-1:
        delay = 24*percent/100
        svg.append(f'<path class="spark" opacity="0" fill="#fff4af" style="animation-delay:{delay:.3f}s" transform="translate({x+81} {y+223})" d="M-2 -9h4v7h7v4H2v7h-4V2h-7v-4h7z"/>')
    frames.append(f"{percent:.4f}%{{transform:translate({x}px,{y+60}px)}}")
svg[0] = svg[0].replace("ROUTE", "".join(frames))
svg.append('<g transform="translate(63 169)"><g class="runner"><g transform="translate(6 0) scale(.75)"><g class="sprite">')
for y,line in enumerate(["    aaa ","  aabbbc"," abbba  ","abkkkba ","bkxkxkb ","abkkkba "," abbabc ","ab b b  "]):
    for x,c in enumerate(line):
        if c!=" ":
            box(x*4,y*4,4,4,dict(a="#f078ff",b="#9238f7",c="#52f3de",k="#090616",x="#ffffff")[c])
svg.append('</g></g></g></g></svg>')
Path("activity.svg").write_text("\n".join(svg)+"\n")
