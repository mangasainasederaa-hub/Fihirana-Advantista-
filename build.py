import sqlite3, json, re, sys, os
D="/tmp/claude-0/-home-claude/37069105-4518-5d5e-be6e-4a289a52bf55/scratchpad/proj/data/"
c=sqlite3.connect(D+"fihirana.db")
BASE="https://pub-9b35c5ed30804d569dd9f76a177acdc0.r2.dev/"
def clean(s): return (s or "").strip()
H=[]
for n,t,comp,au,key,t1,t2,ly,mp in c.execute("select number,title,composer,author,key,theme1,theme2,lyrics,mp3_link from fihirana order by number"):
    mp=clean(mp)
    if mp and not mp.startswith("http"): mp=BASE+mp
    H.append({"n":n,"t":clean(t),"c":clean(comp),"a":clean(au),"k":clean(key),"h":clean(t1),"g":clean(t2),"l":clean(ly).replace("\r",""),"m":mp})
V=[{"r":r,"t":t} for r,t in sqlite3.connect(D+"verset.sqlite").execute("select reference,texte from versets")]
data="var HYMNS="+json.dumps(H,ensure_ascii=False,separators=(",",":"))+";\nvar VERSES="+json.dumps(V,ensure_ascii=False,separators=(",",":"))+";\n"
L=dict(bg="#F5F3EE",card="#FFFFFF",text="#1D2433",sub="#6B7385",line="#E4E1D8",chip="#EEF0F6",pri="#14213D",pri2="#14213D",refr="#FBF3DC",mark="#FFE08A",hdr="#14213D",dim="rgba(20,33,61,.45)")
Dk=dict(bg="#0E1525",card="#18233A",text="#E9E7E1",sub="#98A2B8",line="#26324D",chip="#223050",pri="#E0A526",pri2="#E8B84A",refr="#2A2A22",mark="#6B5513",hdr="#0A101D",dim="rgba(0,0,0,.6)")
themed=open("src/themed.css").read()
def gen(tokens,prefix):
    out=[]
    for rule in re.findall(r'([^{}]+)\{([^{}]*)\}',themed):
        sel,body=rule
        for k,v in tokens.items(): body=body.replace("@%s@"%k,v)
        sels=",".join(("body.dark" if (prefix and s.strip()=="body") else (prefix+" "+s.strip() if prefix else s.strip())) for s in sel.split(","))
        out.append(sels+"{"+body.strip()+"}")
    return "\n".join(out)
css=open("src/style.css").read()+"\n"+gen(L,"")+"\n"+gen(Dk,"body.dark")
html=open("src/index.tpl.html").read().replace("/*CSS*/",css).replace("/*DATA*/",data).replace("/*JS*/",open("src/app.js").read())
os.makedirs("dist",exist_ok=True)
open("dist/index.html","w").write(html)
print(len(H),len(V),len(html))
