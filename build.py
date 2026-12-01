import json,urllib.request,datetime
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":"asaar-elnaharda-site/1.0"})
    return json.load(urllib.request.urlopen(r,timeout=20))
feed=get("https://getdaleelak.com/api/v1/feed.json")
A={a["id"]:a for a in feed["assets"]}
g=A["GOLD21K-EGP"]; u=A["USD-EGP"]
gs=[s for s in g["sellers"] if s.get("sell")]
gl=[s["sell"] for s in gs]
nbe=[s for s in u["sellers"] if "NBE" in s["seller"]]
usd=nbe[0]["sell"] if nbe else u["directions"]["sell"]["best"]["value"]
us=[s["sell"] for s in u["sellers"] if s.get("sell")]
w=get("https://api.open-meteo.com/v1/forecast?latitude=30.04&longitude=31.24&daily=temperature_2m_max,temperature_2m_min&timezone=Africa/Cairo&forecast_days=1")["daily"]
gold=sorted(gl)[len(gl)//2]
t=open("template.html",encoding="utf-8").read()
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
vals={"GOLDSELL":f"{gold:,.0f}","GOLDLO":f"{min(gl):,.0f}","GOLDHI":f"{max(gl):,.0f}","GOLDGLOBAL":f"{g['global']['value']:,.0f}","GOLDSELLERS":"، ".join(s["seller"] for s in gs),
"USD":f"{usd:.2f}","USDLO":f"{min(us):.2f}","USDHI":f"{max(us):.2f}",
"TMAX":f"{w['temperature_2m_max'][0]:.0f}","TMIN":f"{w['temperature_2m_min'][0]:.0f}","UPDATED":now.strftime("%Y-%m-%d %H:%M")}
for k,v in vals.items(): t=t.replace("{{"+k+"}}",v)
assert "{{" not in t
open("index.html","w",encoding="utf-8").write(t)
print(vals)
