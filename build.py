import json,urllib.request,datetime,html,time,re
from zoneinfo import ZoneInfo
from urllib.error import HTTPError
from email.utils import parsedate_to_datetime
BASE="https://asaar-elnaharda.pages.dev/"
YT="https://youtube.com/@MeridianWorldTV"
AYYAM="https://ayyam.com/@moo_hoo"
def rss_videos(limit=6):
    import re
    try:
        rq=urllib.request.Request("https://www.youtube.com/feeds/videos.xml?channel_id=UCPRhsnjTvhylmuQG9UyBUBQ",headers={"User-Agent":"Mozilla/5.0"})
        x=urllib.request.urlopen(rq,timeout=25).read().decode("utf-8","replace")
        out=[]
        for m in re.finditer(r"<entry>(.*?)</entry>",x,re.S):
            e=m.group(1)
            vid=re.search(r"<yt:videoId>(.*?)</yt:videoId>",e)
            t=re.search(r"<title>(.*?)</title>",e,re.S)
            d=re.search(r"<published>(.*?)</published>",e)
            if vid and t: out.append((vid.group(1),html.unescape(t.group(1)),(d.group(1)[:10] if d else "")))
        return out[:limit]
    except Exception:
        return []
VIDEOS=rss_videos()
def get(u):
    last=None
    for i in range(4):
        try:
            r=urllib.request.Request(u,headers={"User-Agent":"asaar-elnaharda-site/1.0"})
            return json.load(urllib.request.urlopen(r,timeout=25))
        except Exception as e:
            last=e
            if i<3: time.sleep(3*(i+1))
    raise last
esc=html.escape
try:
    feed=get("https://getdaleelak.com/api/v1/feed.json")
except Exception:
    print("::error::Could not fetch prices from Daleelak. Keeping the last published site.", flush=True)
    raise
A={a["id"]:a for a in feed["assets"]}
GOV=[("القاهرة",30.04,31.24),("الجيزة",30.01,31.21),("الإسكندرية",31.20,29.92),("القليوبية",30.47,31.18),("بورسعيد",31.27,32.30),("السويس",29.97,32.55),("دمياط",31.42,31.81),("الدقهلية",31.04,31.38),("الشرقية",30.59,31.50),("الغربية",30.79,31.00),("كفر الشيخ",31.11,30.94),("المنوفية",30.56,31.01),("البحيرة",31.04,30.47),("الإسماعيلية",30.60,32.27),("الفيوم",29.31,30.84),("بني سويف",29.07,31.10),("المنيا",28.11,30.75),("أسيوط",27.18,31.18),("سوهاج",26.56,31.70),("قنا",26.16,32.72),("الأقصر",25.70,32.64),("أسوان",24.09,32.90),("البحر الأحمر",27.26,33.81),("الوادي الجديد",25.45,30.55),("مطروح",31.35,27.24),("شمال سيناء",31.13,33.80),("جنوب سيناء",28.24,33.62)]
assert len(GOV)==27 and len({g[0] for g in GOV})==27
WC={0:"صافي",1:"صافي غالباً",2:"غائم جزئياً",3:"غائم",45:"شبورة",48:"شبورة",51:"رذاذ خفيف",53:"رذاذ",55:"رذاذ كثيف",61:"مطر خفيف",63:"مطر",65:"مطر غزير",71:"ثلج خفيف",73:"ثلج",75:"ثلج كثيف",80:"زخات مطر خفيفة",81:"زخات مطر",82:"زخات مطر غزيرة",95:"عواصف رعدية",96:"عواصف رعدية وبرد",99:"عواصف رعدية وبرد"}
lat=",".join(str(g[1]) for g in GOV); lon=",".join(str(g[2]) for g in GOV)
WX_UNAVAILABLE="الطقس مش متاح دلوقتي من المصدر."
def weather():
    url=f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code&timezone=Africa/Cairo&forecast_days=7"
    keys=("time","temperature_2m_max","temperature_2m_min","precipitation_probability_max","weather_code")
    for attempt in range(2):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"asaar-elnaharda-site/1.0"})
            with urllib.request.urlopen(req,timeout=20) as res:
                records=json.load(res)
            if not isinstance(records,list) or len(records)!=len(GOV):
                raise ValueError("unexpected forecast count")
            for record in records:
                d=record["daily"]
                if any(len(d[k])!=7 for k in keys): raise ValueError("incomplete forecast")
                if any(not isinstance(v,(int,float)) for k in keys[1:3] for v in d[k]): raise ValueError("missing temperatures")
                for value in d["time"]: datetime.date.fromisoformat(value)
            print("Open-Meteo fetch OK: one forecast request for 27 governorates",flush=True)
            return records
        except (OSError,ValueError,KeyError,TypeError) as exc:
            delay=10
            retry=not isinstance(exc,HTTPError) or exc.code==429 or exc.code>=500
            if isinstance(exc,HTTPError) and exc.headers and (h:=exc.headers.get("Retry-After")):
                try:
                    delay=max(delay,int(h) if h.isdigit() else (parsedate_to_datetime(h)-datetime.datetime.now(datetime.timezone.utc)).total_seconds())
                except (ValueError,TypeError,OverflowError):
                    delay=60
            if attempt==0 and retry and delay<=60:
                print(f"::warning::Open-Meteo forecast unavailable ({exc}); retrying in {delay:.0f}s",flush=True)
                time.sleep(delay)
                continue
            print(f"::warning::Open-Meteo forecast unavailable ({exc}); publishing prices with weather marked unavailable.",flush=True)
            return None
gw7=weather()
w=gw7[0]["daily"] if gw7 else None
now=datetime.datetime.now(ZoneInfo("Africa/Cairo"))
UPD=now.strftime("%Y-%m-%d %H:%M")
VER=now.strftime("%Y%m%d%H%M")
OBS=min(A["GOLD21K-EGP"]["observedAt"],A["USD-EGP"]["observedAt"])
AR_MONTHS=["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
def ar_ts(dt):
    h=dt.hour%12 or 12
    p="صباحاً" if dt.hour<12 else "مساءً"
    return f"{h}:{dt.minute:02d} {p}، {dt.day} {AR_MONTHS[dt.month-1]}"
OBSC=ar_ts(datetime.datetime.fromisoformat(OBS.replace("Z","+00:00")).astimezone(ZoneInfo("Africa/Cairo")))
def cairo_ts(iso):
    return ar_ts(datetime.datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(ZoneInfo("Africa/Cairo")))
def span(ts):
    u=sorted(set(t for t in ts if t))
    return "" if not u else (cairo_ts(u[0]) if len(u)==1 else f"من {cairo_ts(u[0])} إلى {cairo_ts(u[-1])}")
GOLDC=cairo_ts(A["GOLD21K-EGP"]["observedAt"]); USDC=cairo_ts(A["USD-EGP"]["observedAt"])
price_age=(now-datetime.datetime.fromisoformat(OBS.replace("Z","+00:00"))).total_seconds()/3600
price_old=price_age>6 or any(A[k].get("freshness",{}).get("stale") is True for k in ("GOLD21K-EGP","USD-EGP"))
print(f"Daleelak fetch OK: gold={A['GOLD21K-EGP']['observedAt']} USD={A['USD-EGP']['observedAt']} stale={price_old}",flush=True)
def n(x,d=0): return f"{x:,.{d}f}"
def name(s): return s.get("sellerAr") or s["seller"]
CSS="""*{box-sizing:border-box}body{margin:0;font-family:system-ui,"Segoe UI",Tahoma,sans-serif;background:#f6f4ee;color:#1d1d1b;line-height:1.7}
header{background:#14342b;color:#fff;padding:20px 16px}header a{color:#fff;text-decoration:none}header h1{margin:0;font-size:24px}header p{margin:6px 0 0;opacity:.8;font-size:14px}
nav{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;background:#fff;border-bottom:1px solid #ddd}nav a{white-space:nowrap;padding:6px 14px;border-radius:99px;background:#eee;color:#14342b;text-decoration:none;font-size:14px}
main{max-width:900px;margin:auto;padding:16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.card{background:#fff;border-radius:14px;padding:16px;box-shadow:0 1px 3px #0001}.card h2{margin:0 0 8px;font-size:16px;color:#14342b}.card a{color:inherit;text-decoration:none}
.big{font-size:28px;font-weight:700}.sub{font-size:13px;color:#666;margin-top:4px}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;margin:10px 0}td,th{padding:10px;border-bottom:1px solid #eee;text-align:right;font-size:14px}
footer{padding:24px 16px;text-align:center;color:#666;font-size:12px}.yt{display:block;background:#c4302b;color:#fff;text-align:center;padding:12px;border-radius:12px;text-decoration:none;margin-top:16px}
h2{margin-top:24px}p{margin:8px 0}.gov-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:4px 16px;padding-inline-start:24px}.gov-links a{color:#14342b}
.stat{background:#e8f3ee;color:#14342b;border-radius:10px;padding:12px 14px;font-size:16px;font-weight:600;border-inline-start:4px solid #577e70;margin:0 0 16px}.stat.old{background:#fff1d6;color:#623900;border-inline-start-color:#a45600}.stat b{font-weight:700}.ts{display:block;font-size:12px;color:#666;margin:2px 0 6px}.ts.old{color:#a35a00}"""
NAV=[("index.html","الرئيسية"),("gold.html","الذهب"),("dollar.html","الدولار"),("currencies.html","العملات"),("silver.html","الفضة"),("news.html","ملخص النهاردة"),("weather.html","الطقس"),("egypt-weather.html","طقس المحافظات"),("metro.html","المترو"),("gold-guide.html","دليل الذهب"),("governorates.html","المحافظات")]
WROTE=[]; SKIPPED=[]; PAGES=[]
def _norm(x):
    x=re.sub(r"(آخر تحديث: )\d{4}-\d\d-\d\d \d\d:\d\d( \(وقت بناء الموقع)",r"\1BUILD\2",x)
    return re.sub(r"\?v=\d+","?v=VER",x)
def page(fn,title,desc,body,h1=None):
    PAGES.append((fn,title))
    nav="".join(f'<a href="{f}">{t}</a>' for f,t in NAV)
    status_class="stat old" if price_old else "stat"
    warning=" · تنبيه: دي آخر أسعار متاحة من المصدر وممكن تكون اتغيرت." if price_old else ""
    stat=f'<div class="{status_class}" id="lv-stat" data-gen="{esc(OBS)}" data-stale="{int(price_old)}">آخر تحديث للأسعار: {OBSC} (أقدم سعر في الصفحة، توقيت القاهرة){warning}</div>' if ('lv-' in body or 'data-live' in body or 'id="calc"' in body) else ""
    out=f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE}{fn[:-5] if fn not in ('index.html',) else ''}">
<style>{CSS}</style><script data-goatcounter="https://asaar-elnaharda.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></head><body>
<header><h1><a href="index.html">{esc(h1 or "أسعار النهاردة")}</a></h1><p>الذهب، الدولار، الطقس، ومترو القاهرة. بتتحدث كل يوم.</p></header>
<nav>{nav}</nav><main>{stat}{body}
<a class="yt" href="{YT}" rel="noopener">شوف الشورتات على يوتيوب</a></main>
<footer>آخر تحديث: {UPD} (وقت بناء الموقع، توقيت القاهرة)<br>أسعار الذهب والدولار من <a href="https://getdaleelak.com" rel="noopener">دليلك (getdaleelak.com)</a>، الطقس من <a href="https://open-meteo.com" rel="noopener">Open-Meteo</a>، المترو من <a href="https://www.cairo.gov.eg/ar/governorate-services/transportation-services/metro/metro-tickets/" rel="noopener">محافظة القاهرة</a>. الأسعار استرشادية وليست نصيحة مالية، اتأكد من البائع قبل الشراء.<br><b>تابعنا:</b> <a href="{YT}" rel="noopener">قناة نشرة الجيب على يوتيوب</a> · <a href="{AYYAM}" rel="noopener">قناة أيام</a><br><a href="about.html">عن الموقع</a> · <a href="privacy.html">سياسة الخصوصية</a> · <a href="history.html">أرشيف الأسعار</a> · <a href="all.html">كل الصفحات</a></footer>
<script src="live.js?v={VER}" charset="utf-8" defer></script>
<script src="wx.js?v={VER}" charset="utf-8" defer></script>
</body></html>'''
    import re as _re
    out=_re.sub(r'href="index\.html"','href="/"',out)
    out=_re.sub(r'href="([A-Za-z0-9_-]+)\.html"',r'href="\1"',out)
    out=_re.sub(r'href="([A-Za-z0-9_-]+)\.html#',r'href="\1#',out)
    try:
        old=open(fn,encoding="utf-8").read()
    except OSError:
        old=None
    if old is not None and _norm(old)==_norm(out):
        if old!=out:
            # content unchanged, but the build stamp / asset version must not go stale
            open(fn,"w",encoding="utf-8").write(out); WROTE.append(fn); return
        SKIPPED.append(fn); return
    open(fn,"w",encoding="utf-8").write(out); WROTE.append(fn)
# data
g21=A["GOLD21K-EGP"]; g24=A["GOLD24K-EGP"]; g18=A["GOLD18K-EGP"]; gp=A["GOLDPOUND-EGP"]; u=A["USD-EGP"]
gs=[s for s in g21["sellers"] if s.get("sell")]; gl=sorted(s["sell"] for s in gs); gold=round((gl[0]+gl[-1])/2)
nbe=[s for s in u["sellers"] if "NBE" in s["seller"]]
usd=nbe[0]["sell"] if nbe else u["directions"]["sell"]["best"]["value"]
us=[s["sell"] for s in u["sellers"] if s.get("sell")]
tmax=w["temperature_2m_max"][0] if w else None; tmin=w["temperature_2m_min"][0] if w else None
wx_card=f"{tmax:.0f}° / {tmin:.0f}°" if w else "غير متاح"
wx_cairo=f"النهاردة العظمى {tmax:.0f}° والصغرى {tmin:.0f}° مئوية." if w else WX_UNAVAILABLE

# --- price history: the source's own daily range, merged into history.json so the archive outlives its 30-day window
HIST="history.json"
try:
    _hist={r["d"]:r for r in json.load(open(HIST,encoding="utf-8")) if isinstance(r,dict) and r.get("d")}
except Exception:
    _hist={}
def _merge(aid):
    _gold=aid.startswith("GOLD")
    for _pt in ((A.get(aid) or {}).get("series") or []):
        _d=_pt.get("date"); _lo=_pt.get("sellLo"); _hi=_pt.get("sellHi")
        if not _d or _lo is None or _hi is None: continue
        _r=_hist.setdefault(_d,{"d":_d})
        _r["glo" if _gold else "ulo"]=round(float(_lo),2)
        _r["ghi" if _gold else "uhi"]=round(float(_hi),2)
_merge("GOLD21K-EGP"); _merge("USD-EGP")
_today=datetime.datetime.now(ZoneInfo("Africa/Cairo")).strftime("%Y-%m-%d")
_r=_hist.setdefault(_today,{"d":_today})
_r.setdefault("glo",round(min(gl),2)); _r.setdefault("ghi",round(max(gl),2))
_r.setdefault("ulo",round(min(us),2)); _r.setdefault("uhi",round(max(us),2))
_hist=sorted(_hist.values(),key=lambda r:r["d"],reverse=True)
json.dump(_hist,open(HIST,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
def _arday(s):
    _d=datetime.date.fromisoformat(s); return f"{_d.day} {AR_MONTHS[_d.month-1]} {_d.year}"
def _rng(r,pfx,d=0):
    lo=r.get(pfx+"lo"); hi=r.get(pfx+"hi")
    if lo is None or hi is None: return "—","—"
    return f"من {n(lo,d)} إلى {n(hi,d)}", n((lo+hi)/2,d)
_hr="".join(f'<tr><td>{_arday(r["d"])}</td><td>{_rng(r,"g",0)[0]}</td><td>{_rng(r,"g",0)[1]}</td><td>{_rng(r,"u",2)[0]}</td><td>{_rng(r,"u",2)[1]}</td></tr>' for r in _hist[:180])
with open("history.csv","w",encoding="utf-8") as _f:
    _f.write("date,gold21_sell_min,gold21_sell_max,gold21_sell_mid,usd_sell_min,usd_sell_max,usd_sell_mid\n")
    for _r2 in sorted(_hist,key=lambda r:r["d"]):
        _g=_rng(_r2,"g"); _u=_rng(_r2,"u")
        _gm=_r2.get("glo"); _gh=_r2.get("ghi"); _um=_r2.get("ulo"); _uh=_r2.get("uhi")
        _f.write("%s,%s,%s,%s,%s,%s,%s\n"%(_r2["d"],
            "" if _gm is None else _gm, "" if _gh is None else _gh, "" if _gm is None or _gh is None else round((_gm+_gh)/2),
            "" if _um is None else _um, "" if _uh is None else _uh, "" if _um is None or _uh is None else round((_um+_uh)/2,2)))
_gold_days=[r for r in _hist if r.get("glo") is not None]
page("history.html","أرشيف أسعار الذهب والدولار في مصر يوم بيوم",
 "جدول يومي لسعر جرام الذهب عيار 21 وسعر الدولار في مصر، بالتاريخ ووقت رصد المصدر. صفحة ثابتة تقدر تنقل منها الأرقام.",
 f'''<h2>أرشيف الأسعار يوم بيوم</h2>
<p>كل صف هو سعر يوم واحد، من نفس المصدر اللي بيغذي باقي الموقع (<a href="https://getdaleelak.com" rel="noopener">دليلك</a>). المدى هو أقل وأعلى سعر بيع مسجّل في اليوم، ومنصّف المدى هو (أقل سعر + أعلى سعر) ÷ 2. الصفحة دي بتتحفظ عندنا يوم بعد يوم، فالأرقام القديمة مش بتتمسح لما المصدر يشيلها من نافذته.</p>
<div class="stat">عندنا <b>{len(_gold_days)}</b> يوم مسجّل، من {_arday(_gold_days[-1]["d"])} لحد {_arday(_gold_days[0]["d"])}.</div>
<div style="overflow-x:auto"><table><thead><tr><th>اليوم</th><th>ذهب عيار 21 (بيع)</th><th>منتصف المدى (ذهب)</th><th>الدولار (بيع)</th><th>منتصف المدى (دولار)</th></tr></thead><tbody>{_hr}</tbody></table></div>
<p class="sub">الأسعار استرشادية ومش نصيحة مالية. نفس البيانات متاحة كملف <a href="history.csv">CSV</a> لو حبيت تستخدمها أو تقتبسها.</p>
<p>الصفحات الحية: <a href="gold.html">أسعار الذهب النهاردة</a> · <a href="dollar.html">سعر الدولار النهاردة</a> · <a href="gold-guide.html">دليل جرام الذهب</a>.</p>''')
# index
body=f'''<div class="grid">
<div class="card"><h2><a href="gold.html">🥇 منتصف مدى محلات الصاغة – عيار 21</a></h2><div class="big" id="lv-gold">{n(gold)} جنيه</div><small class="ts" id="src-gold">آخر تحديث للمصدر: {GOLDC}</small><div class="sub" id="lv-gold-sub">منتصف المدى عند {len(gs)} محلات صاغة: من {n(min(gl))} إلى {n(max(gl))} للجرام، والرقم ده هو منتصف المدى. أسعار محلات مش السعر الرسمي. السعر العالمي المحسوب {n(g21["global"]["value"])}.</div></div>
<div class="card"><h2><a href="dollar.html">💵 الدولار</a></h2><div class="big" id="lv-usd">{usd:.2f} جنيه</div><small class="ts" id="src-usd">آخر تحديث للمصدر: {USDC}</small><div class="sub" id="lv-usd-sub">سعر البيع في البنك الأهلي المصري. في البنوك من {min(us):.2f} إلى {max(us):.2f}.</div></div>
<div class="card"><h2><a href="weather.html">⛅ طقس القاهرة</a></h2><div class="big" id="wx-card" data-lat="30.04" data-lon="31.24">{wx_card}</div><div class="sub">العظمى والصغرى النهاردة.</div></div>
<div class="card"><h2><a href="metro.html">🚇 المترو</a></h2><div class="big">10 إلى 20 جنيه</div><div class="sub">حسب عدد المحطات.</div></div>
</div>
<h2>صفحات الأسعار</h2><p>كل صفحة فيها الجدول الكامل والمصدر: <a href="gold.html">أسعار الذهب</a>، <a href="dollar.html">سعر الدولار</a>، <a href="currencies.html">أسعار العملات</a>، <a href="silver.html">سعر الفضة</a>، <a href="news.html">ملخص النهاردة</a>، <a href="weather.html">طقس القاهرة</a>، <a href="egypt-weather.html">طقس كل المحافظات</a>، <a href="metro.html">أسعار تذاكر المترو</a>، <a href="gold-guide.html">دليل جرام الذهب</a>، <a href="governorates.html">الأسعار والطقس في كل محافظة</a>، <a href="history.html">أرشيف الأسعار يوم بيوم</a>.</p>'''
if VIDEOS:
    items="".join(f'<li><a href="https://www.youtube.com/watch?v={v}" rel="noopener">{esc(t)}</a> <span class="sub">{d}</span></li>' for v,t,d in VIDEOS)
    body+=f'<h2>آخر الفيديوهات من القناة</h2><ul class="vids">{items}</ul><p class="sub"><a href="{YT}" rel="noopener">كل الفيديوهات على قناة نشرة الجيب</a> · <a href="{AYYAM}" rel="noopener">فيديوهات كوميدية على أيام</a></p>'
else:
    # A failed feed fetch must never delete a working section: reuse the last published block.
    try:
        _prev=open("index.html",encoding="utf-8").read()
    except OSError:
        _prev=""
    _m=re.search(r'<h2>آخر الفيديوهات من القناة</h2>.*?</p>',_prev,re.S)
    if _m:
        body+=_m.group(0)
        print("::warning::YouTube feed unavailable; keeping the last published videos block",flush=True)
    else:
        print("::warning::YouTube feed unavailable and no previous videos block to keep",flush=True)
home_body=body
# gold
def goldtable(a,label):
    rows="".join(f'<tr><td>{esc(name(s))}</td><td>{n(s["buy"],2)}</td><td>{n(s["sell"],2)}</td></tr>' for s in a["sellers"] if s.get("buy") and s.get("sell"))
    return f'<h2>{label}</h2><div data-live="gt" data-asset="{a["id"]}" data-src="{cairo_ts(a["observedAt"]) if a.get("observedAt") else ""}"><table><tr><th>المحل</th><th>شراء منك</th><th>بيع لك</th></tr>{rows}</table></div>' if rows else ""
body=f'''<h2>منتصف مدى سعر الذهب عيار 21 في محلات الصاغة النهاردة</h2>
<p class="sub" id="lv-time"></p>
<p id="lv-gold-p">الرقم اللي فوق هو منتصف المدى بين أقل وأعلى سعر بيع عند {len(gs)} محلات صاغة، والأرقام اللي بتتنشر في الأخبار سعر مرجعي منفصل، فممكن يختلفوا في الوقت أو في المرجع.</p>
<p>"بيع لك" هو اللي بتدفعه لما تشتري، و"شراء منك" هو اللي المحل بيدفعه لما تبيع له.</p>
{goldtable(g21,"عيار 21 (جنيه للجرام)")}{goldtable(g24,"عيار 24 (جنيه للجرام)")}{goldtable(g18,"عيار 18 (جنيه للجرام)")}{goldtable(gp,"الجنيه الذهب (جنيه)")}
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية، اتأكد من المحل قبل الشراء أو البيع.</p>'''
page("gold.html","سعر الذهب النهاردة في مصر عيار 21 و24 و18","أسعار الذهب في مصر النهاردة لعيار 21 و24 و18 والجنيه الذهب عند أكتر من محل، بتتحدث كل يوم.",body)
# dollar
rows="".join(f'<tr><td>{esc(name(s))}</td><td>{s["buy"]:.2f}</td><td>{s["sell"]:.2f}</td></tr>' for s in u["sellers"] if s.get("buy") and s.get("sell"))
bm=u.get("benchmark") or {}
bmtxt=f'<p>السعر الرسمي المرجعي: شراء {bm["buy"]:.2f}، بيع {bm["sell"]:.2f} جنيه.</p>' if bm.get("buy") else ""
body=f'''<h2>سعر الدولار النهاردة في البنوك المصرية</h2>
<p class="sub" id="lv-time"></p>
<p id="lv-usd-p">سعر البيع في البنك الأهلي المصري {usd:.2f} جنيه. في البنوك الأخرى من {min(us):.2f} إلى {max(us):.2f} جنيه. السعر العالمي {u["global"]["value"]:.2f} جنيه.</p>{bmtxt}
<div data-live="ut" data-src="{USDC}"><table><tr><th>البنك</th><th>شراء منك</th><th>بيع لك</th></tr>{rows}</table></div>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية، اسأل البنك قبل أي معاملة.</p>'''
page("dollar.html","سعر الدولار النهاردة في البنوك المصرية","سعر الدولار مقابل الجنيه المصري النهاردة في البنك الأهلي وباقي البنوك، شراء وبيع.",body)
# weather
days=["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"]
rows=""
for i,d in enumerate(w["time"] if w else []):
    dt=datetime.date.fromisoformat(d); p=w["precipitation_probability_max"][i]
    rows+=f'<tr><td>{days[dt.weekday()]} {d}</td><td>{w["temperature_2m_max"][i]:.0f}°</td><td>{w["temperature_2m_min"][i]:.0f}°</td><td>{"-" if p is None else f"{p:.0f}%"}</td></tr>'
body=f'''<h2>طقس القاهرة لمدة 7 أيام</h2>
<p id="wx-day" data-lat="30.04" data-lon="31.24">{wx_cairo}</p>
<table id="wx-week" data-lat="30.04" data-lon="31.24"><tr><th>اليوم</th><th>العظمى</th><th>الصغرى</th><th>احتمال المطر</th></tr>{rows}</table>
<p>المصدر: <a href="https://open-meteo.com" rel="noopener">Open-Meteo</a>، إحداثيات وسط القاهرة.</p>'''
page("weather.html","طقس القاهرة النهاردة وتوقعات 7 أيام","درجات الحرارة العظمى والصغرى واحتمال المطر في القاهرة للأيام السبعة الجاية.",body)
# metro
body='''<h2>أسعار تذاكر مترو الأنفاق</h2>
<p>سعر التذكرة بيتحدد بعدد المحطات اللي بتقطعها.</p>
<table><tr><th>المسافة</th><th>جمهور</th><th>كبار السن فوق 60 والجيش والشرطة</th><th>ذوي الإعاقة</th></tr>
<tr><td>9 محطات</td><td>10 جنيه</td><td>5 جنيه</td><td>5 جنيه</td></tr>
<tr><td>16 محطة</td><td>12 جنيه</td><td>6 جنيه</td><td>5 جنيه</td></tr>
<tr><td>23 محطة</td><td>15 جنيه</td><td>8 جنيه</td><td>5 جنيه</td></tr>
<tr><td>39 محطة</td><td>20 جنيه</td><td>10 جنيه</td><td>5 جنيه</td></tr></table>
<h2>الاشتراك الشهري (جمهور)</h2>
<table><tr><th>المناطق</th><th>السعر</th></tr><tr><td>منطقة</td><td>390 جنيه</td></tr><tr><td>منطقتين</td><td>440 جنيه</td></tr><tr><td>ثلاث أو أربع مناطق</td><td>510 جنيه</td></tr><tr><td>خمس أو ست مناطق</td><td>600 جنيه</td></tr></table>
<p>المصدر: <a href="https://www.cairo.gov.eg/ar/governorate-services/transportation-services/metro/metro-tickets/" rel="noopener">بوابة محافظة القاهرة</a>. الأسعار بتتغير بقرار من الجهة المسؤولة، راجع الموقع الرسمي أو شباك التذاكر.</p>'''
page("metro.html","أسعار تذاكر مترو الأنفاق في القاهرة","أسعار تذاكر مترو القاهرة حسب عدد المحطات والاشتراك الشهري، من موقع محافظة القاهرة.",body)

# governorates

rows=""
GOVJ=json.dumps([[g[0],g[1],g[2]] for g in GOV],ensure_ascii=False)
for (nm,_,_),r in zip(GOV,gw7 or []):
    d=r["daily"]; c=d["weather_code"][0]
    rows+=f'<tr><td>{nm}</td><td>{d["temperature_2m_max"][0]:.0f}°</td><td>{d["temperature_2m_min"][0]:.0f}°</td><td>{WC.get(c,"غير متاح")}</td></tr>'
body=f'''<h2>طقس محافظات مصر النهاردة</h2>
<p>درجات الحرارة العظمى والصغرى وحالة الجو في 27 محافظة، محسوبة لعاصمة كل محافظة.</p>
{f'<p id="wx-note" class="sub wx-old">{WX_UNAVAILABLE}</p>' if not gw7 else ""}
<table id="wx-govs" data-coords='{GOVJ}'><tr><th>المحافظة</th><th>العظمى</th><th>الصغرى</th><th>الحالة</th></tr>{rows}</table>
<p>المصدر: <a href="https://open-meteo.com" rel="noopener">Open-Meteo</a>.</p>'''
page("egypt-weather.html","طقس محافظات مصر النهاردة","درجات الحرارة العظمى والصغرى وحالة الطقس في كل محافظات مصر السبع والعشرين النهاردة.",body)
# about / privacy
body=f'''<h2>عن الموقع</h2>
<p>"أسعار النهاردة" موقع بيجمع في صفحة واحدة أسعار الذهب والدولار في مصر وطقس القاهرة وأسعار تذاكر المترو. الأرقام بتتحدث تلقائياً كذا مرة في اليوم من مصادر مذكورة تحت كل جدول.</p>
<p>الموقع تابع لقناة <a href="{YT}" rel="noopener">نشرة الجيب على يوتيوب (@MeridianWorldTV)</a>، اللي بتنزل شورتات يومية بنفس المواضيع.</p>
<p>الأسعار استرشادية وللمعلومات فقط، وليست نصيحة مالية أو استثمارية. اتأكد دايماً من البائع أو البنك قبل أي معاملة.</p>'''
page("about.html","عن موقع أسعار النهاردة","تعرف على موقع أسعار النهاردة ومصادر بياناته.",body)
body='''<h2>سياسة الخصوصية</h2>
<p>الموقع ما بيطلبش منك تسجيل ولا بيجمع اسمك أو بريدك. بنستخدم GoatCounter لعدّ الزيارات، وهو بيعدّ الزيارات من غير كوكيز ومن غير تخزين بيانات شخصية دائمة.</p>
<p>الموقع مستضاف على Cloudflare Pages، ومزود الاستضافة ممكن يسجل بيانات تقنية زي عنوان IP لأغراض التشغيل والأمان، حسب سياسته.</p>
<p>لو فعّلنا إعلانات جوجل (Google AdSense) مستقبلاً، جوجل وشركاؤها ممكن يستخدموا ملفات تعريف الارتباط (كوكيز) لعرض إعلانات بناءً على زياراتك لهذا الموقع ومواقع أخرى. تقدر تتحكم في ده من إعدادات إعلانات جوجل، وتقدر تمنع الكوكيز من إعدادات متصفحك.</p>
<p>الموقع بيحمّل بياناته من مصادر خارجية مذكورة في أسفل الصفحات، ولا بيشارك معاها بيانات عنك.</p>
<p>صفحة "ملخص النهاردة" فيها مشغل فيديو يوتيوب مضمّن، ويوتيوب (جوجل) ممكن يضع كوكيز ويجمع بيانات حسب سياسته لما الفيديو يتحمّل.</p>
<p>أي تغيير في السياسة هيتنشر على هذه الصفحة.</p>'''
page("privacy.html","سياسة الخصوصية | أسعار النهاردة","سياسة الخصوصية وملفات تعريف الارتباط في موقع أسعار النهاردة.",body)

# currencies
def pick(a):
    c=[x for x in a["sellers"] if x.get("buy") and x.get("sell")]
    if c: return sorted(c,key=lambda x:x["sell"])[len(c)//2]
    se=sorted(x["sell"] for x in a["sellers"] if x.get("sell")); bu=sorted(x["buy"] for x in a["sellers"] if x.get("buy"))
    if not a["sellers"] and a.get("series"):
        z=a["series"][-1]; return {"sell":z["sellLo"],"buy":z["buyLo"],"seller":"سعر السوق المرجعي"}
    if se and bu: return {"sell":se[len(se)//2],"buy":bu[len(bu)//2],"seller":"منتصف المدى"}
CN={"USD":"الدولار الأمريكي","EUR":"اليورو","GBP":"الجنيه الإسترليني","SAR":"الريال السعودي","AED":"الدرهم الإماراتي","KWD":"الدينار الكويتي","CAD":"الدولار الكندي","AUD":"الدولار الأسترالي","QAR":"الريال القطري","OMR":"الريال العماني","BHD":"الدينار البحريني","JOD":"الدينار الأردني","CNY":"اليوان الصيني"}
CNJ=esc(json.dumps([[k+"-EGP",v] for k,v in CN.items()],ensure_ascii=False),quote=True)
CURSPAN=span([A[k+"-EGP"]["observedAt"] for k in CN if k+"-EGP" in A])
def med2(a,key):
    l=sorted(x[key] for x in a["sellers"] if x.get(key))
    return l[len(l)//2] if l else None
crow=""
for k,v in CN.items():
    a=A.get(k+"-EGP")
    if not a: continue
    _bu=sorted(x["buy"] for x in a["sellers"] if x.get("buy")); _se=sorted(x["sell"] for x in a["sellers"] if x.get("sell"))
    mb=(_bu[0]+_bu[-1])/2 if _bu else None; ms=(_se[0]+_se[-1])/2 if _se else None
    if mb is None or ms is None: continue
    ncnt=len([x for x in a["sellers"] if x.get("sell")])
    crow+=f'<tr><td>{v}</td><td>{mb:.2f}</td><td>{ms:.2f}</td><td>منتصف مدى {ncnt} بنك</td></tr>'
body=f'''<h2>أسعار العملات مقابل الجنيه المصري النهاردة</h2>
<p>الرقم ده منتصف المدى بين أقل وأعلى سعر عند البنوك المدرجة لكل عملة، وعددها مكتوب جنبه، مش سعر بنك واحد. "شراء منك" هو اللي بيدفعوه لما تبيع، و"بيع لك" هو اللي بتدفعه لما تشتري. الدولار له <a href="dollar.html">صفحة بتفاصيل كل بنك</a>.</p>
<div data-live="cur" data-map="{CNJ}" data-src="{CURSPAN}"><table><tr><th>العملة</th><th>شراء منك</th><th>بيع لك</th><th>عند</th></tr>{crow}</table></div>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية، اسأل البنك قبل أي معاملة.</p>'''
page("currencies.html","أسعار العملات النهاردة في مصر | يورو وريال ودرهم","سعر اليورو والجنيه الإسترليني والريال السعودي والدرهم الإماراتي وباقي العملات مقابل الجنيه المصري النهاردة.",body)
# silver
SV=[("SILVER999-EGP","فضة عيار 999"),("SILVER925-EGP","فضة عيار 925"),("SILVER900-EGP","فضة عيار 900"),("SILVER800-EGP","فضة عيار 800"),("SILVER600-EGP","فضة عيار 600"),("SILVERPOUND-EGP","جنيه الفضة")]
SVJ=esc(json.dumps([[k,l] for k,l in SV],ensure_ascii=False),quote=True)
srow=""
for k,l in SV:
    a=A.get(k)
    if not a: continue
    b=pick(a)
    if b: srow+=f'<tr><td>{l}</td><td>{b["buy"]:.2f}</td><td>{b["sell"]:.2f}</td><td>{esc(name(b))}</td></tr>'
body=f'''<h2>سعر الفضة النهاردة في مصر</h2>
<p>أسعار الفضة بالجنيه المصري للجرام (وجنيه الفضة للقطعة). "بيع لك" هو اللي بتدفعه لما تشتري، و"شراء منك" هو اللي بيدفعوه لما تبيع. السعر ده منتصف مدى المحلات المدرجة، والعمود الأخير بيقول مصدر السعر.</p>
<div data-live="sv" data-map="{SVJ}"><table><tr><th>العيار</th><th>شراء منك</th><th>بيع لك</th><th>عند</th></tr>{srow}</table></div>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية، اتأكد من المحل قبل الشراء أو البيع.</p>'''
page("silver.html","سعر الفضة النهاردة في مصر عيار 925 و999","سعر جرام الفضة في مصر النهاردة لعيار 999 و925 و900 و800 وجنيه الفضة.",body)
# karat and coin pages: one page per karat, each with its own numbers
KARAT_PAGES=[
 ("gold-21.html",g21,"عيار 21","سعر الذهب عيار 21 النهاردة في مصر | جرام الذهب","سعر جرام الذهب عيار 21 النهاردة في محلات الصاغة المصرية، شراء وبيع، بيتحدث من دليلك.","عيار 21 هو الأكثر تداولاً في مصر، وده اللي بيتقال عليه \"الذهب\" في السوق العادي."),
 ("gold-24.html",g24,"عيار 24","سعر الذهب عيار 24 النهاردة في مصر | جرام الذهب","سعر جرام الذهب عيار 24 النهاردة في محلات الصاغة المصرية، شراء وبيع، بيتحدث من دليلك.","عيار 24 هو الذهب الخالص تقريباً، ونادر اللي يتلبس، واستخدامه الأكثر في الاستثمار والسبائك."),
 ("gold-18.html",g18,"عيار 18","سعر الذهب عيار 18 النهاردة في مصر | جرام الذهب","سعر جرام الذهب عيار 18 النهاردة في محلات الصاغة المصرية، شراء وبيع، بيتحدث من دليلك.","عيار 18 فيه 75% ذهب، وبيتستخدم كتير في المشغولات اللي بتلبس كل يوم."),
 ("gold-pound.html",gp,"الجنيه الذهب","سعر الجنيه الذهب النهاردة في مصر | 8 جرام عيار 21","سعر الجنيه الذهب النهاردة في مصر عند محلات الصاغة، شراء وبيع، بيتحدث من دليلك.","الجنيه الذهب وزنه 8 جرام عيار 21، وسعره بيتحرك مع سعر الجرام."),
]
def avg(a):
    _l=[s2["sell"] for s2 in a["sellers"] if s2.get("sell")]
    return round((min(_l)+max(_l))/2) if _l else 0
g24a=avg(g24); g21a=avg(g21); g18a=avg(g18)
for fn,a,label,title,desc,note in KARAT_PAGES:
    av=avg(a)
    piece=(label=="الجنيه الذهب")
    head="سعر الجنيه الذهب النهاردة في محلات الصاغة" if piece else f"سعر جرام الذهب {label} النهاردة في محلات الصاغة"
    unit="للقطعة" if piece else "للجرام"
    tbl="سعر الجنيه الذهب (للقطعة)" if piece else "سعر جرام " + label + " (جنيه للجرام)"
    body=f'''<h2>{head}</h2>
<p class="sub" id="lv-time"></p>
<p>{note}</p>
<p>منتصف المدى النهاردة {n(av)} جنيه {unit}، عند {len([s2 for s2 in a["sellers"] if s2.get("sell")])} محلات مدرجة. "بيع لك" هو اللي بتدفعه لما تشتري، و"شراء منك" هو اللي المحل بيدفعه لما تبيع له.</p>
{goldtable(a, tbl)}
<h2>مقارنة العيارات النهاردة</h2>
<table><tr><th>العيار</th><th>منتصف المدى</th><th>التفاصيل</th></tr>
<tr><td>عيار 24</td><td>{n(g24a)} جنيه للجرام</td><td><a href="gold-24.html">سعر عيار 24</a></td></tr>
<tr><td>عيار 21</td><td>{n(g21a)} جنيه للجرام</td><td><a href="gold-21.html">سعر عيار 21</a></td></tr>
<tr><td>عيار 18</td><td>{n(g18a)} جنيه للجرام</td><td><a href="gold-18.html">سعر عيار 18</a></td></tr>
<tr><td>الجنيه الذهب</td><td>{n(avg(gp))} جنيه للقطعة</td><td><a href="gold-pound.html">سعر الجنيه الذهب</a></td></tr>
</table>
<p>الأسعار دي منتصف مدى أسعار محلات صاغة مش السعر الرسمي، والمصنعية بتتضاف فوقها. شوف <a href="gold.html">صفحة الذهب الرئيسية</a> و<a href="gold-guide.html">دليل جرام الذهب</a>.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية، اتأكد من المحل قبل الشراء أو البيع.</p>'''
    page(fn,title,desc,body)
# silver karat pages
for fn,k,label in [("silver-925.html","SILVER925-EGP","عيار 925"),("silver-999.html","SILVER999-EGP","عيار 999")]:
    a=A.get(k)
    if not a: continue
    b=pick(a)
    if not b: continue
    body=f'''<h2>سعر جرام الفضة {label} النهاردة في مصر</h2>
<p class="sub" id="lv-time"></p>
<p>سعر البيع النهاردة {b["sell"]:.2f} جنيه للجرام، والشراء {b["buy"]:.2f} جنيه، عند {esc(name(b))}.</p>
<table><tr><th>العيار</th><th>شراء منك</th><th>بيع لك</th></tr>{srow}</table>
<p>شوف كمان <a href="silver.html">كل أسعار الفضة</a> و<a href="gold.html">أسعار الذهب</a>.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية.</p>'''
    page(fn,f"سعر الفضة {label} النهاردة في مصر",f"سعر جرام الفضة {label} النهاردة في مصر، شراء وبيع، بيتحدث من دليلك.",body)
NEWPAGES=["gold-21.html","gold-24.html","gold-18.html","gold-pound.html","silver-925.html","silver-999.html"]
# daily summary
def mv(a,key="sellLo",back=1):
    sr=a["series"]; t=sr[-1][key]; p=sr[-1-back][key]; d=t-p; pc=d/p*100 if p else 0
    return t,p,d,pc
def phrase(name_,a,unit,dec,back=1,when="إمبارح"):
    t,p,d,pc=mv(a,back=back)
    if abs(pc)<0.05: mvt="ثابت تقريباً"
    else: mvt=("ارتفع" if d>0 else "نزل")+f" {abs(d):,.{dec}f} {unit} ({abs(pc):.1f}%)"
    return f"<li><b>{name_}</b>: أقل سعر بيع النهاردة {t:,.{dec}f} {unit}، مقابل {p:,.{dec}f} {when}، يعني {mvt}.</li>"
bk=min(7,len(g21["series"])-1)
l1="".join([phrase("الذهب عيار 21",g21,"جنيه للجرام",0),phrase("الدولار",u,"جنيه",2),phrase("الفضة عيار 925",A["SILVER925-EGP"],"جنيه للجرام",2)])
l7="".join([phrase("الذهب عيار 21",g21,"جنيه للجرام",0,bk,"من أسبوع"),phrase("الدولار",u,"جنيه",2,bk,"من أسبوع"),phrase("الفضة عيار 925",A["SILVER925-EGP"],"جنيه للجرام",2,bk,"من أسبوع")])
rain=w["precipitation_probability_max"] if w else None
wl=f"النهاردة في القاهرة العظمى {w['temperature_2m_max'][0]:.0f}° والصغرى {w['temperature_2m_min'][0]:.0f}°، واحتمال المطر {rain[0]}%. بكرة العظمى {w['temperature_2m_max'][1]:.0f}° والصغرى {w['temperature_2m_min'][1]:.0f}°، واحتمال المطر {rain[1]}%." if w else WX_UNAVAILABLE
body=f'''<h2>ملخص النهاردة: {UPD[:10]}</h2>
<p class="sub" id="lv-time"></p>
<p>ملخص بيتكتب أوتوماتيك كل يوم من الأرقام الحقيقية اللي بتتنشر في صفحات الموقع. بنقارن أقل سعر بيع في السوق النهاردة بأسعار إمبارح.</p>
<h2>الأسعار مقارنة بإمبارح</h2><ul id="lv-l1">{l1}</ul>
<h2>الأسعار مقارنة بأسبوع فات</h2><ul id="lv-l7">{l7}</ul>
<h2>الطقس</h2><p>{wl}</p>
<p>التفاصيل الكاملة: <a href="gold.html">الذهب</a>، <a href="dollar.html">الدولار</a>، <a href="silver.html">الفضة</a>، <a href="weather.html">الطقس</a>.</p>
<h2>من قناتنا على يوتيوب</h2>
<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:12px"><iframe style="position:absolute;top:0;left:0;width:100%;height:100%;border:0" src="https://www.youtube.com/embed/videoseries?list=UUPRhsnjTvhylmuQG9UyBUBQ" title="فيديوهات قناة ميريديان" loading="lazy" allowfullscreen></iframe></div>
<p><a href="{YT}" rel="noopener">افتح القناة على يوتيوب</a>.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a> للأسعار، و<a href="https://open-meteo.com" rel="noopener">Open-Meteo</a> للطقس. الأسعار استرشادية وليست نصيحة مالية.</p>'''
page("news.html","ملخص النهاردة: أسعار الذهب والدولار والفضة والطقس مقارنة بإمبارح","ملخص يومي لحركة أسعار الذهب والدولار والفضة في مصر مقارنة بإمبارح وبأسبوع فات، مع طقس القاهرة.",body)
# ---- content pages: gold guide + governorates ----
def med(a,k):
    l=sorted(s[k] for s in a["sellers"] if s.get(k)); return l[len(l)//2] if l else None
m24s,m24b=med(g24,"sell"),med(g24,"buy"); m21s,m21b=med(g21,"sell"),med(g21,"buy"); m18s,m18b=med(g18,"sell"),med(g18,"buy")
pds=med(gp,"sell")
spread=m21s-m21b
CALC=f'data-s24="{m24s}" data-b24="{m24b}" data-s21="{m21s}" data-b21="{m21b}" data-s18="{m18s}" data-b18="{m18b}"'
body=f'''<h2>دليل جرام الذهب في مصر</h2>
<p class="sub" id="lv-time"></p>
<p>الذهب في مصر بيتباع بالجرام، وسعر الجرام بيختلف حسب العيار. الصفحة دي بتشرح يعني إيه عيار، وإزاي تحسب تكلفة اللي بتشتريه أو بتبيعه، وإيه الفرق بين سعر الشراء والبيع. والأسعار اللي تحت أحدث أسعار من دليلك.</p>
<div class="grid">
<div class="card"><h2>🥇 منتصف مدى محلات الصاغة – عيار 21</h2><div class="big" id="lv-gold">{n(gold)} جنيه</div><small class="ts" id="src-gold">آخر تحديث للمصدر: {GOLDC}</small><div class="sub" id="lv-gold-sub">منتصف المدى عند {len(gs)} محلات صاغة: من {n(min(gl))} إلى {n(max(gl))} للجرام، والرقم ده هو منتصف المدى. أسعار محلات مش السعر الرسمي. السعر العالمي المحسوب {n(g21["global"]["value"])}.</div></div>
<div class="card"><h2>الجنيه الذهب</h2><div class="big"><span id="lv-pound">{n(pds)}</span> جنيه</div><div class="sub">سعر البيع للقطعة (وسيط المحلات).</div></div>
</div>
<h2>يعني إيه عيار؟</h2>
<p>العيار بيقيس نسبة الذهب الخالص في القطعة من 24 جزء. عيار 24 هو الذهب الخالص تقريباً. عيار 21 معناه 21 جزء ذهب من 24، يعني 87.5%. وعيار 18 معناه 75%. الباقي معادن تانية بتخلي القطعة أقوى. علشان كده الجرام من عيار 24 أغلى من 21، وده أغلى من 18.</p>
<h2>إزاي تحسب تكلفة الذهب اللي هتشتريه</h2>
<p>اضرب عدد الجرامات في سعر الجرام للعيار، وبعدين ضيف المصنعية (أجر تصنيع القطعة) اللي المحل بيحددها. المصنعية بتختلف من محل لمحل ومن قطعة لقطعة، فاسأل عنها قبل ما تدفع. جرب الحاسبة:</p>
<div class="card" id="calc" {CALC}>
<p><label>عدد الجرامات <input id="calc-g" type="number" min="0" step="0.5" value="10" style="width:90px;padding:6px"></label>
 <label>العيار <select id="calc-k" style="padding:6px"><option value="21">21</option><option value="24">24</option><option value="18">18</option></select></label></p>
<p>لو بتشتري (سعر البيع للمشتري): <b id="calc-buy">…</b> <span id="calc-buy-u">جنيه تقريباً، من غير مصنعية.</span></p>
<p>لو بتبيع (سعر الشراء من المحل): <b id="calc-sell">…</b> <span id="calc-sell-u">جنيه تقريباً.</span></p>
<p class="sub">الحساب بوسيط أسعار المحلات من دليلك، تقدير استرشادي مش سعر نهائي.</p>
</div>
<h2>الفرق بين سعر الشراء والبيع</h2>
<p>سعر "بيع لك" هو اللي بتدفعه لما تشتري، و"شراء منك" هو اللي المحل بيدفعه لما تبيع له. الفرق بينهم هو هامش المحل، وغالباً لما تبيع قطعة اشتريتها مصنعيتها مش بترجع. النهاردة الفرق بين الوسيطين في عيار 21 حوالي <b><span id="lv-spread">{n(spread)}</span> جنيه</b> في الجرام.</p>
<h2>الجنيه الذهب والسبائك</h2>
<p>الجنيه الذهب بيتباع بالقطعة، وبيتحسب تقريباً على إنه 8 جرام عيار 21، وسعره بيزيد على حساب الجرامات بهامش المحل. السبائك بتتباع بوزنها وبمصنعية أقل في العادة من المشغولات.</p>
<h2>أسعار الجرام عند المحلات</h2>
{goldtable(g24,"عيار 24 (جنيه للجرام)")}{goldtable(g21,"عيار 21 (جنيه للجرام)")}{goldtable(g18,"عيار 18 (جنيه للجرام)")}
<h2>قبل ما تشتري</h2>
<ul><li>اطلب فاتورة فيها العيار والوزن والمصنعية.</li><li>اتأكد إن القطعة مختومة بالعيار.</li><li>قارن بين أكتر من محل، الأرقام فوق بتساعدك تعرف المدى الطبيعي للسعر.</li><li>الأسعار هنا استرشادية، السعر النهائي هو اللي بيتفق عليه مع المحل.</li></ul>
<p>شوف كمان: <a href="gold.html">أسعار الذهب النهاردة</a>، <a href="governorates.html">الأسعار والطقس في كل محافظة</a>.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a>. الأسعار استرشادية وليست نصيحة مالية، اتأكد من المحل قبل الشراء أو البيع.</p>'''
page("gold-guide.html","دليل جرام الذهب في مصر: العيارات والمصنعية وحاسبة السعر","شرح عيارات الذهب 24 و21 و18، إزاي تحسب سعر الجرام والمصنعية، والفرق بين سعر الشراء والبيع، مع حاسبة بأسعار حية.",body)
# --- صفحات أسئلة (النص من Gemini، والأرقام بتتحسب من نفس بناء الموقع)
QA1='''<h2>ليه سعر جرام الذهب مختلف من محل صاغة لمحل؟</h2>

<p>لما بتنزل تشتري ذهب في مصر، طبيعي تلاقي إن سعر الجرام مش ثابت في كل المحلات. النهاردة مثلًا، رصدنا تفاوت في أسعار المحلات المدرجة عندنا؛ أرخص محل بيبيع بسعر [MIN] جنيه (آخر تحديث: [UPD])، في حين إن أغلى محل وصل سعره إلى [MAX] جنيه (آخر تحديث: [UPD]). ده معناه إن في فرق قدره [SPREAD] جنيه (آخر تحديث: [UPD]) في الجرام الواحد، ودي بيانات مجمعة من [SHOPS] محل صاغة (آخر تحديث: [UPD]).</p>

<p>التفاوت ده مش معناه إن في محل بيغشك ومحل تاني أمين، لكنه راجع لعوامل سوقية وتجارية بتختلف من مكان للتاني، وأهمها:</p>

<ul>
  <li>المصنعية: تكلفة تشكيل القطعة الذهبية وتصميمها، وبتختلف حسب الشركة المنتجة وشغل القطعة نفسه.</li>
  <li>هامش المحل: كل تاجر بيحدد هامش ربح ومصاريف تشغيل خاصة بيه، زي إيجار المحل ومرتبات الموظفين، وده بيظهر في السعر النهائي.</li>
  <li>العيار والدمغة: الذهب المدموغ والمضمون من مصلحة الدمغة والموازين بيكون ليه تسعير واضح، وأحيانًا بتحصل فروقات طفيفة بين السبائك، الجنيهات الذهب، والمشغولات.</li>
  <li>الفرق بين سعر البيع والشراء: بعض المحلات بتعتمد سياسة تسعير مرنة شوية عشان تغطي تذبذبات السوق اليومية، فبتزود أو تقلل في سعر العرض.</li>
</ul>

<p>عشان تعرف السعر العادل قبل ما تدفع فلوسك وتشتري، اتبع الخطوات البسيطة دي:</p>

<ul>
  <li>قارن الأسعار بين أكتر من محل موثوق في نفس المنطقة وفي نفس التوقيت، لأن السعر ممكن يتحرك خلال اليوم.</li>
  <li>اطلب من البائع يفصل لك السعر في الفاتورة: سعر الجرام الخام لوحده، وقيمة المصنعية والدمغة لوحدها.</li>
  <li>اسأل عن سياسة "الكاش باك" أو قيمة الخصم لو قررت ترجع القطعة وتبيعها للمحل نفسه بعدين.</li>
  <li>تأكد من وجود فاتورة رسمية مكتوب فيها الوزن بالجرام بدقة، العيار، وسعر الجرام وقت الشراء.</li>
</ul>

<p>المعلومات المعروضة هنا هي لأغراض توعوية وإخبارية فقط، ولا تُعد بأي شكل نصيحة استثمارية أو توجيهًا للبيع أو الشراء.</p>
<p>الأرقام المذكورة مستندة إلى بيانات محلات صاغة مدرجة في موقعنا، وقد تختلف الأسعار الفعلية من محل لآخر حسب التوقيت والمصنعية.</p>'''
QA2='''<h2>مين بيحدد سعر الذهب في مصر؟</h2>

<p>كتير مننا بيسأل: إزاي سعر الذهب بيتحدد في السوق المصري كل يوم؟ الموضوع بيمشي في سلسلة واضحة بتبدأ من بره مصر وتنتهي عندك في محل الصاغة. في البداية، بيتحدد سعر أونصة الذهب عالميًا في البورصات الدولية، وده بيكون بالدولار الأمريكي. بعد كده، بيتم تحويل السعر ده للجنيه المصري بناءً على سعر صرف الدولار في السوق المحلي، واللي وصل النهاردة إلى [USD] جنيه (آخر تحديث: [UPD]). في الخطوة الأخيرة، بيتقسم السعر على وزن الأونصة عشان نوصل لسعر الجرام الخام حسب كل عيار، زي عيار 24 أو 21 أو 18.</p>

<p>لكن لو ركزت شوية، هتلاحظ إن السعر في المحلات مش دايمًا مطابق تمامًا للحسبة العالمية دي. وده اللي بنسميه "علاوة السوق" أو الفجوة التسعيرية. النهاردة، منتصف المدى لسعر الجرام في المحلات المدرجة عندنا هو [AVG] جنيه (آخر تحديث: [UPD])، مقابل السعر العالمي المحسوب اللي وصل لـ [GLOBAL] جنيه (آخر تحديث: [UPD]). ده معناه إن في علاوة سوق قدرها [PREMIUM] جنيه (آخر تحديث: [UPD])، بنسبة زيادة تصل إلى [PCT]% (آخر تحديث: [UPD]).</p>

<p>السؤال المهم هنا: ليه العلاوة دي بتتغير من وقت للتاني ومش بتفضل رقم ثابت؟ الإجابة في آليات العرض والطلب داخل مصر:</p>

<ul>
  <li>حجم الطلب المحلي: لما الإقبال على شراء الذهب في مصر بيزيد فجأة، المعروض في السوق بيقل، فالتجار بيرفعوا السعر المحلي فوق السعر العالمي.</li>
  <li>تكاليف الاستيراد والسيولة: قيود الاستيراد أو نقص المعروض من الذهب الخام بيخلوا التجار يحملوا تكاليف إضافية على سعر الجرام.</li>
  <li>التحوط من تذبذب السوق: في أوقات التغييرات السريعة في أسعار الصرف، محلات الصاغة بتحط هامش أمان مؤقت عشان تحمي نفسها من الخسارة وقت إعادة التسعير.</li>
</ul>

<p>المعلومات المعروضة هنا هي لأغراض توعوية وإخبارية فقط، ولا تُعد بأي شكل نصيحة استثمارية أو توجيهًا للبيع أو الشراء.</p>
<p>الأرقام المذكورة مستندة إلى بيانات محلات صاغة مدرجة في موقعنا، وقد تختلف الأسعار الفعلية من محل لآخر حسب التوقيت والمصنعية.</p>'''
QA3='''<h2>المصنعية والفرق بين سعر الشراء والبيع</h2>

<p>لما تيجي تشتري أو تبيع ذهب، دايمًا هتلاقي سعرين مكتوبين على الشاشة أو في نشرة الأسعار: سعر البيع (اللي المحل بيبيعلك بيه) وسعر الشراء (اللي المحل بيشتري بيه منك). النهاردة، بالنسبة لعيار 21 اللي هو الأكتر انتشارًا في مصر، سعر البيع واصل [SELL21] جنيه (آخر تحديث: [UPD])، وسعر الشراء [BUY21] جنيه (آخر تحديث: [UPD]). يعني الفرق بين السعرين النهاردة هو [DIFF21] جنيه (آخر تحديث: [UPD]) في كل جرام.</p>

<p>عشان تكون فاهم فلوسك بتروح فين بالظبط، لازم تفرق بين حاجتين أساسيتين: المصنعية وهامش المحل.</p>

<ul>
  <li>المصنعية: هي الأجرة اللي بتدفعها مقابل تحويل الذهب الخام لمشغولات زي غوايش أو خواتم أو سلاسل. الفلوس دي بتغطي شغل الورش، المصانع، الضريبة، والدمغة. وللأسف، المصنعية دي بتتخصم منك ومش بترجع لما تيجي تبيع الذهب تاني.</li>
  <li>هامش المحل (الفرق بين البيع والشراء): ده ربح التاجر نفسه من عملية التداول، وبيكون موجود عشان يغطي مخاطرة تغير السعر اللحظي ومصاريف المحل. الفرق ده بيكون موجود حتى لو بتشتري سبيكة أو جنيه ذهب.</li>
</ul>

<p>إزاي بقى تحسب اللي بتدفعه زيادة بالورقة والقلم عشان تبقى داخل الصاغة وأنت فاهم كل حاجة؟ العملية بسيطة جدًا:</p>

<table>
  <tr>
    <th>العنصر</th>
    <th>طريقة الحساب</th>
  </tr>
  <tr>
    <td>قيمة الذهب الخام</td>
    <td>وزن القطعة بالجرام × سعر الجرام المعلن (بيع)</td>
  </tr>
  <tr>
    <td>إجمالي المصنعية والدمغة</td>
    <td>وزن القطعة بالجرام × قيمة مصنعية الجرام الواحد</td>
  </tr>
  <tr>
    <td>الفرق اللحظي (السبريد)</td>
    <td>سعر البيع [SELL21] جنيه (آخر تحديث: [UPD]) - سعر الشراء [BUY21] جنيه (آخر تحديث: [UPD]) = [DIFF21] جنيه (آخر تحديث: [UPD])</td>
  </tr>
</table>

<p>دايمًا قبل ما تتمم عملية الشراء، اجمع قيمة المصنعية مع الفرق بين سعر البيع والشراء. الرقم اللي هيطلعلك هو بالظبط التكلفة الإضافية اللي بتدفعها فوق قيمة الذهب الخام اللي هتاخده في إيدك.</p>

<p>المعلومات المعروضة هنا هي لأغراض توعوية وإخبارية فقط، ولا تُعد بأي شكل نصيحة استثمارية أو توجيهًا للبيع أو الشراء.</p>
<p>الأرقام المذكورة مستندة إلى بيانات محلات صاغة مدرجة في موقعنا، وقد تختلف الأسعار الفعلية من محل لآخر حسب التوقيت والمصنعية.</p>'''
_qa_min=round(min(gl)); _qa_max=round(max(gl)); _qa_glob=round(g21["global"]["value"])
_qa_sell=round(med2(g21,"sell") or gold); _qa_buy=round(med2(g21,"buy") or gold)
_qa_prem=gold-_qa_glob; _qa_pct=(_qa_prem/_qa_glob*100) if _qa_glob else 0
def _qa(t):
    for _k,_v in (("[MIN]",n(_qa_min)),("[MAX]",n(_qa_max)),("[SPREAD]",n(_qa_max-_qa_min)),("[SHOPS]",str(len(gs))),
                  ("[GLOBAL]",n(_qa_glob)),("[AVG]",n(gold)),("[PREMIUM]",n(_qa_prem)),("[PCT]","%.1f"%_qa_pct),
                  ("[USD]","%.2f"%usd),("[SELL21]",n(_qa_sell)),("[BUY21]",n(_qa_buy)),("[DIFF21]",n(_qa_sell-_qa_buy)),
                  ("[UPD]",OBSC)):
        t=t.replace(_k,_v)
    return t
page("gold-shop-price-difference.html","ليه سعر جرام الذهب مختلف من محل لمحل؟ | أسعار النهاردة","ليه سعر جرام الذهب مختلف من محل صاغة لمحل في مصر، الفرق النهاردة بالأرقام وأسبابه، وإزاي تعرف السعر العادل.",_qa(QA1))
page("who-sets-gold-price.html","مين بيحدد سعر الذهب في مصر؟ | أسعار النهاردة","سلسلة تحديد سعر الذهب في مصر: الأونصة العالمية، الدولار، العيار، وعلاوة السوق المحلي بعلاوة النهاردة.",_qa(QA2))
page("gold-workmanship.html","المصنعية والفرق بين سعر الشراء والبيع في الذهب | أسعار النهاردة","يعني إيه مصنعية الذهب، وليه المحل بيبيع أغلى مما بيشتري، والفرق النهاردة لكل عيار بالأرقام.",_qa(QA3))
# governorates
SLUG=["cairo","giza","alexandria","qalyubia","port-said","suez","damietta","dakahlia","sharqia","gharbia","kafr-el-sheikh","monufia","beheira","ismailia","fayoum","beni-suef","minya","asyut","sohag","qena","luxor","aswan","red-sea","new-valley","matrouh","north-sinai","south-sinai"]
assert len(SLUG)==27 and len(set(SLUG))==27
home_govs="".join(f'<li><a href="gov-{slug}.html">{esc(gov[0])}</a></li>' for slug,gov in zip(SLUG,GOV))
home_body+=f'<section aria-labelledby="home-gov-title"><h2 id="home-gov-title">الأسعار والطقس حسب المحافظة</h2><ul class="gov-links">{home_govs}</ul></section>'
page("index.html","أسعار النهاردة | الذهب والدولار والطقس والمترو في مصر","أسعار الذهب عيار 21 والدولار في مصر وطقس القاهرة وأسعار تذاكر المترو، بتتحدث كل يوم.",home_body)
GP=[]
cards=f'''<div class="grid">
<div class="card"><h2><a href="gold.html">🥇 منتصف مدى محلات الصاغة – عيار 21</a></h2><div class="big" id="lv-gold">{n(gold)} جنيه</div><small class="ts" id="src-gold">آخر تحديث للمصدر: {GOLDC}</small><div class="sub" id="lv-gold-sub">منتصف المدى عند {len(gs)} محلات صاغة: من {n(min(gl))} إلى {n(max(gl))} للجرام، والرقم ده هو منتصف المدى. أسعار محلات مش السعر الرسمي. السعر العالمي المحسوب {n(g21["global"]["value"])}.</div></div>
<div class="card"><h2><a href="dollar.html">💵 الدولار</a></h2><div class="big" id="lv-usd">{usd:.2f} جنيه</div><small class="ts" id="src-usd">آخر تحديث للمصدر: {USDC}</small><div class="sub" id="lv-usd-sub">سعر البيع في البنك الأهلي المصري. في البنوك من {min(us):.2f} إلى {max(us):.2f}.</div></div></div>'''
for i,((gname,glat,glon),r) in enumerate(zip(GOV,gw7 or [{} for _ in GOV])):
    d=r.get("daily"); sl=SLUG[i]; fn=f"gov-{sl}.html"; GP.append(fn)
    rows=""
    for j,dd in enumerate(d["time"] if d else []):
        dt=datetime.date.fromisoformat(dd); p=d["precipitation_probability_max"][j]; c=d["weather_code"][j]
        rows+=f'<tr><td>{days[dt.weekday()]} {dd}</td><td>{d["temperature_2m_max"][j]:.0f}°</td><td>{d["temperature_2m_min"][j]:.0f}°</td><td>{WC.get(c,"غير متاح")}</td><td>{"-" if p is None else f"{p:.0f}%"}</td></tr>'
    others="، ".join(f'<a href="gov-{SLUG[k]}.html">{GOV[k][0]}</a>' for k in range(27) if k!=i)
    c0=d["weather_code"][0] if d else None
    wx_local=f'العظمى {d["temperature_2m_max"][0]:.0f}° والصغرى {d["temperature_2m_min"][0]:.0f}° مئوية، والجو {WC.get(c0,"غير متاح")}.' if d else WX_UNAVAILABLE
    body=f'''<h2>أسعار الذهب والدولار وطقس {gname} النهاردة</h2>
<p class="sub" id="lv-time"></p>
{cards}
<p>الأسعار دي أسعار السوق المصري من دليلك، ومش مقسّمة حسب المحافظة. اسأل المحل أو البنك في {gname} عن السعر النهائي والمصنعية. التفاصيل: <a href="gold.html">أسعار الذهب</a>، <a href="dollar.html">سعر الدولار</a>، <a href="gold-guide.html">دليل جرام الذهب</a>.</p>
<h2>طقس {gname} النهاردة</h2>
<p id="wx-day" data-lat="{glat}" data-lon="{glon}">{wx_local}</p>
<table id="wx-week" data-shape="w" data-lat="{glat}" data-lon="{glon}"><tr><th>اليوم</th><th>العظمى</th><th>الصغرى</th><th>الحالة</th><th>احتمال المطر</th></tr>{rows}</table>
<p>الطقس محسوب لعاصمة المحافظة. المصدر: <a href="https://open-meteo.com" rel="noopener">Open-Meteo</a>.</p>
<h2>محافظات تانية</h2><p>{others}.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a> للأسعار. الأسعار استرشادية وليست نصيحة مالية.</p>'''
    page(fn,f"أسعار الذهب والدولار وطقس {gname} النهاردة",f"سعر الذهب عيار 21 والدولار وطقس {gname} لمدة 7 أيام، بتتحدث أوتوماتيك.",body)
lis="".join(f'<li><a href="{GP[i]}">{GOV[i][0]}</a>: العظمى {gw7[i]["daily"]["temperature_2m_max"][0]:.0f}° والصغرى {gw7[i]["daily"]["temperature_2m_min"][0]:.0f}°</li>' for i in range(27)) if gw7 else "".join(f'<li><a href="{GP[i]}">{esc(GOV[i][0])}</a></li>' for i in range(27))
body=f'''<h2>الأسعار والطقس في كل محافظة</h2>
<p>صفحة لكل محافظة من محافظات مصر السبع والعشرين، فيها أسعار الذهب والدولار الحية وتوقعات الطقس لمدة 7 أيام. أسعار الذهب والدولار هي أسعار السوق المصري من دليلك ومش مقسّمة حسب المحافظة، والطقس محسوب لعاصمة كل محافظة.</p>
{f"<p>{WX_UNAVAILABLE}</p>" if not gw7 else ""}
<ul>{lis}</ul>
<p>شوف كمان: <a href="gold-guide.html">دليل جرام الذهب</a>، <a href="gold.html">أسعار الذهب</a>، <a href="dollar.html">سعر الدولار</a>، <a href="egypt-weather.html">جدول طقس المحافظات</a>.</p>
<p>المصدر: <a href="https://getdaleelak.com" rel="noopener">دليلك</a> للأسعار و<a href="https://open-meteo.com" rel="noopener">Open-Meteo</a> للطقس.</p>'''
page("governorates.html","أسعار الذهب والدولار وطقس كل محافظات مصر","صفحة لكل محافظة مصرية فيها سعر الذهب والدولار وتوقعات الطقس لمدة 7 أيام.",body)
# --- all.html: a plain list of every page, linked from every footer, so discovery never depends on the sitemap
_TITLES=dict(PAGES); _seen=set()
def _li(f):
    if f in _seen or f=="all.html": return ""
    _seen.add(f); return f'<li><a href="{f}">{esc(_TITLES.get(f,f))}</a></li>'
_SECS=[]
for _name,_fs in [("الأسعار","index.html gold.html dollar.html currencies.html silver.html news.html weather.html egypt-weather.html metro.html".split()),
                  ("أدلة","gold-guide.html governorates.html history.html".split())]:
    _l="".join(_li(f) for f in _fs)
    if _l: _SECS.append(f"<h2>{_name}</h2><ul>{_l}</ul>")
_l="".join(_li(f) for f in GP)
if _l: _SECS.append(f"<h2>المحافظات</h2><ul>{_l}</ul>")
_l="".join(_li(f) for f in [x for x,_ in PAGES])
if _l: _SECS.append(f"<h2>صفحات تانية</h2><ul>{_l}</ul>")
_NP=len(_seen)+1
page("all.html","كل صفحات أسعار النهاردة","فهرس كل صفحات الموقع: أسعار الذهب والدولار والفضة والعملات والطقس والمترو وصفحات المحافظات.",
     f"<h2>كل صفحات الموقع</h2><p>{_NP} صفحة، كلها بتتحدث أوتوماتيك.</p>"+"".join(_SECS)+'<p><a href="index.html">ارجع للرئيسية</a></p>')
EXTRA=["gold-guide.html","governorates.html"]+GP
LM=now.strftime("%Y-%m-%d")
_ALLP=["index.html","gold.html","dollar.html","currencies.html","silver.html","news.html","weather.html","egypt-weather.html","metro.html","about.html","privacy.html","history.html","all.html","gold-shop-price-difference.html","who-sets-gold-price.html","gold-workmanship.html"]+NEWPAGES+EXTRA
urls="".join(f"<url><loc>{BASE}{'' if f=='index.html' else f[:-5]}</loc><lastmod>{LM}</lastmod></url>" for f in _ALLP)
# guard: home and the price pages must carry the same source batch stamp from this same run
_ih=open("index.html",encoding="utf-8").read(); _gh=open("gold.html",encoding="utf-8").read(); _dh=open("dollar.html",encoding="utf-8").read()
if not (GOLDC in _ih and GOLDC in _gh):
    raise SystemExit(f"build aborted: home and gold page disagree on the source time ({GOLDC})")
if not (USDC in _ih and USDC in _dh):
    raise SystemExit(f"build aborted: home and dollar page disagree on the source time ({USDC})")
if f'id="lv-gold">{n(gold)} جنيه' not in _ih:
    raise SystemExit("build aborted: home gold card does not match the gold average")
open("sitemap.xml","w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
CORE=["index.html","gold.html","dollar.html","gold-21.html","weather.html","metro.html","gold-guide.html","governorates.html"]
core="".join(f"<url><loc>{BASE}{'' if f=='index.html' else f[:-5]}</loc><lastmod>{LM}</lastmod></url>" for f in CORE)
open("sitemap-core.xml","w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{core}</urlset>')
open("robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\nSitemap: {BASE}sitemap-core.xml\n")

# --- 301s من المسارات القديمة على نسخة github.io (uoklee.github.io/asaar-elnaharda/...)
_rd=["/asaar-elnaharda / 301","/asaar-elnaharda/ / 301","/asaar-elnaharda/index.html / 301"]
for _f in _ALLP:
    _clean="/" if _f=="index.html" else "/"+_f[:-5]
    if _clean=="/": continue
    _rd.append(f"/asaar-elnaharda/{_f} {_clean} 301")
    _rd.append(f"/asaar-elnaharda{_clean} {_clean} 301")
_rd.append("/asaar-elnaharda/* /:splat 301")
open("_redirects","w").write("\n".join(_rd)+"\n")
# --- 404: صفحة مش موجودة، بترجع 404 حقيقي بدل نسخة من الرئيسية
_404 = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>الصفحة مش موجودة | أسعار النهاردة</title><meta name="robots" content="noindex,follow">
<link rel="icon" href="/favicon.ico"></head>
<body style="margin:0;font-family:system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif;background:#f7f5ef;color:#1d1d1b;line-height:1.7">
<header style="background:#0f3d2e;color:#fff;padding:18px 16px"><div style="max-width:900px;margin:0 auto"><a href="/" style="color:#fff;text-decoration:none;font-size:22px;font-weight:700">أسعار النهاردة</a></div></header>
<main style="max-width:900px;margin:0 auto;padding:40px 16px">
<h1 style="font-size:28px;margin:0 0 12px">الصفحة مش موجودة</h1>
<p style="font-size:17px;margin:0 0 24px">الرابط اللي فتحته مش موجود على الموقع. يمكن الرابط قديم أو فيه غلطة إملائية.</p>
<h2 style="font-size:19px;margin:0 0 10px">الصفحات اللي بتتحدث كل يوم</h2>
<ul style="font-size:17px;margin:0 0 24px;padding-inline-start:22px">
<li><a href="/">الرئيسية</a></li>
<li><a href="/gold">أسعار الذهب النهاردة</a></li>
<li><a href="/dollar">سعر الدولار في البنوك</a></li>
<li><a href="/weather">الطقس</a></li>
<li><a href="/metro">مترو القاهرة</a></li>
<li><a href="/all">كل صفحات الموقع</a></li>
</ul>
<p style="font-size:15px;color:#5b5b56">لو الرابط وصلك من حد، ارجع للرئيسية أو ابعتلنا الرابط الغلط.</p>
</main></body></html>"""
open("404.html","w",encoding="utf-8").write(_404)

# --- IndexNow: ping Bing (and Yandex) with every URL on every build. Free, no account, no quota.
IK="3a7f19c4e0b28d56fa1c4b70e9d382af"
open(IK+".txt","w").write(IK)
try:
    import json as _json, urllib.request as _ur
    _pl=[BASE+("" if f=="index.html" else f[:-5]) for f in _ALLP]
    _rq=_ur.Request("https://api.indexnow.org/indexnow",
        data=_json.dumps({"host":"asaar-elnaharda.pages.dev","key":IK,"keyLocation":f"{BASE}{IK}.txt","urlList":_pl}).encode(),
        headers={"Content-Type":"application/json; charset=utf-8"})
    with _ur.urlopen(_rq,timeout=15) as _rs: print("indexnow",_rs.status,len(_pl),flush=True)
except Exception as _e: print("indexnow failed",_e,flush=True)


open("_headers","w").write("""/*
  Cache-Control: no-cache, must-revalidate
  CDN-Cache-Control: no-store

/live.js
  ! Cache-Control
  ! CDN-Cache-Control
  Cache-Control: public, max-age=31536000, immutable
  CDN-Cache-Control: max-age=31536000

/wx.js
  ! Cache-Control
  ! CDN-Cache-Control
  Cache-Control: public, max-age=31536000, immutable
  CDN-Cache-Control: max-age=31536000
""")

# redirect stubs for the old github.io copy (served from /docs)
import os, xml.etree.ElementTree as _ET
os.makedirs("docs", exist_ok=True)
open("docs/.nojekyll","w").write("")
_root=_ET.parse("sitemap.xml").getroot()
for _u in _root:
    _tgt=_u[0].text
    _rel=_tgt[len(BASE):]
    _fn="index.html" if _rel=="" else _rel+".html"
    open("docs/"+_fn,"w",encoding="utf-8").write(
      '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
      f'<meta name="robots" content="noindex,follow"><link rel="canonical" href="{_tgt}">'
      f'<meta http-equiv="refresh" content="0; url={_tgt}"><title>\u0627\u0646\u062a\u0642\u0644 \u0627\u0644\u0645\u0648\u0642\u0639</title></head>'
      f'<body style="font-family:system-ui;text-align:center;padding:40px"><p>\u0627\u0644\u0645\u0648\u0642\u0639 \u0627\u062a\u0646\u0642\u0644 \u0625\u0644\u0649 \u0639\u0646\u0648\u0627\u0646 \u062c\u062f\u064a\u062f.</p>'
      f'<p><a href="{_tgt}">{_tgt}</a></p>'
      f'<script>location.replace("{_tgt}")</script></body></html>')
print("docs stubs", len(os.listdir("docs")))

print(f"pages written={len(WROTE)} skipped={len(SKIPPED)}",flush=True)
print("no content change" if not WROTE else "content changed",flush=True)
print("ok",gold,usd,tmax)
