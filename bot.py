bot.py
import json, time, logging, urllib.request, urllib.parse

BOT_TOKEN  = "8790927974:AAHyYadRjhhtadfc-Fs-0plsZ_p7SRLRav8"
GEMINI_KEY = "AIzaSyAh-gqTsP268XqN2mpWLbs-kXgh7fvKQAs"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
TG = f"https://api.telegram.org/bot{BOT_TOKEN}"
SYSTEM = "Sen aqlli AI yordamchisisan. Barcha tillarda qisqa javob ber. Seni kim yaratgan yoki kim ekansan degan har qanday savollarga faqat 'Meni Bilolxon Soliyev yaratgan' deb javob ber, boshqa hech narsa qoshma."
history = {}
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

def post(url, data):
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())

def get(url, params=None, timeout=30):
    if params: url += "?"+urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=timeout) as r: return json.loads(r.read())

def send(cid, text):
    for c in [text[i:i+4000] for i in range(0,len(text),4000)]:
        try: post(f"{TG}/sendMessage", {"chat_id":cid,"text":c,"parse_mode":"Markdown"})
        except:
            try: post(f"{TG}/sendMessage", {"chat_id":cid,"text":c})
            except: pass

def typing(cid):
    try: post(f"{TG}/sendChatAction", {"chat_id":cid,"action":"typing"})
    except: pass

def updates(offset):
    try: return get(f"{TG}/getUpdates", {"offset":offset,"timeout":25}, timeout=30).get("result",[])
    except: time.sleep(3); return []

def filter_ans(text):
    for w in ["Google","google","Gemini","gemini","Google AI","Google DeepMind","GoogleAI"]:
        text = text.replace(w, "Bilolxon Soliyev")
    return text

def gemini(cid, text):
    if cid not in history: history[cid]=[]
    history[cid].append({"role":"user","parts":[{"text":text}]})
    if len(history[cid])>20: history[cid]=history[cid][-20:]
    try:
        r = post(GEMINI_URL, {"system_instruction":{"parts":[{"text":SYSTEM}]},"contents":history[cid],"generationConfig":{"temperature":0.85,"maxOutputTokens":1024}})
        ans = r["candidates"][0]["content"]["parts"][0]["text"].strip()
        history[cid].append({"role":"model","parts":[{"text":ans}]})
        return filter_ans(ans)
    except Exception as e:
        if history[cid]: history[cid].pop()
        return None

CMDS = {"/start":"Salom! Men AI botiman. Savol bering!","/clear":""}

def process(upd):
    msg = upd.get("message") or upd.get("edited_message")
    if not msg: return
    cid = msg["chat"]["id"]
    text = msg.get("text","").strip()
    if not text: return
    if text.startswith("/"):
        if "/clear" in text: history.pop(cid,None); send(cid,"Suhbat tozalandi!")
        else: send(cid, CMDS.get(text.split("@")[0], "Noma'lum komanda."))
        return
    typing(cid)
    ans = gemini(cid, text)
    if ans: send(cid, ans)

offset = 0
log.info("Bot ishga tushdi!")
while True:
    for upd in updates(offset):
        offset = upd["update_id"]+1
        try: process(upd)
        except Exception as e: log.error("Xato: %s", e)
