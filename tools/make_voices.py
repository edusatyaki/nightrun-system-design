import json,re,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1]
# speaker -> (voice, rate wpm, pitch factor)
VO={"a":("Aman (English (India))",182,1.0),"k":("Aman (English (India))",188,1.06),"v":("Aman (English (India))",172,0.93),
"f":("Aman (English (India))",190,1.09),"d":("Aman (English (India))",178,0.96),"m":("Aman (English (India))",168,0.9),
"r":("Tara (English (India))",182,1.0),"s":("Tara (English (India))",188,1.07),"n":("Tara (English (India))",178,0.96),"p":("Tara (English (India))",184,1.04)}
def norm(t):
    t=t.replace("HimalayanTreks","Himalayan Treks").replace("himalayantreks.in","himalayan treks dot in")
    t=re.sub(r"₹\s?([\d.,]+)( lakh| crore)?",lambda m:m.group(1)+(m.group(2) or "")+" rupees",t)
    t=re.sub(r"\bweb-(\d)",r"web \1",t)
    t=re.sub(r"(\d)\s?ms\b",r"\1 milliseconds",t)
    t=re.sub(r"\bp(9\d)\b",r"P \1",t)
    t=t.replace("vCPU"," v CPU").replace("→"," to ").replace("hash(key)","hash of the key").replace("hash(id)","hash of the ID").replace("trekker_id","trekker ID")
    t=t.replace("/v1"," slash v 1").replace("/v2"," slash v 2").replace("GET /v2/home","get slash v 2 slash home").replace("api.himalayan treks dot in","API dot himalayan treks dot in")
    t=t.replace("...","…").replace("😂","").replace("(we'll call it a batch)",", we'll call it a batch,")
    t=re.sub(r"[\U0001F000-\U0001FFFF☀-➿️✅✓✗]","",t)
    return re.sub(r"\s+"," ",t).strip()
def one(x):
    f=f"{OUT}/{x['k']}.mp3"
    if os.path.exists(f):return
    v,r,p=VO[x["s"]];a=f"{W}/raw_{x['k']}.aiff"
    subprocess.run(["say","-v",v,"-r",str(r),"-o",a,norm(x["t"])],check=True)
    af=f"asetrate=22050*{p},aresample=24000,atempo={1/p:.4f}," if p!=1 else "aresample=24000,"
    af+="silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-18:TP=-2"
    subprocess.run(["ffmpeg","-v","error","-y","-i",a,"-af",af,"-ac","1","-ar","24000","-b:a","40k",f],check=True);os.remove(a)
L=json.load(open(f"{W}/lines.json"))
with ThreadPoolExecutor(8) as ex:list(ex.map(one,L))
print(len(L),"done")
