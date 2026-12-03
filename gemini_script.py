#!/usr/bin/env python3
"""usage: python gemini_script.py "topic"  (empty topic -> picks a line from topics.txt by day of year)  -> tagged.txt
env: GEMINI_API_KEY (required), GEMINI_MODEL (optional; khaali chhodo to gemini-3.8-flash, phir flash-lite fallback)"""
import datetime, json, os, sys, time, urllib.error, urllib.request
topic = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
if not topic:
    L = [l.strip() for l in open("topics.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
    topic = L[datetime.date.today().timetuple().tm_yday % len(L)]
print("TOPIC:", topic)
prompt = open("gemini_prompt.md", encoding="utf-8").read().split("=====PROMPT=====")[-1].strip().replace("{TOPIC}", topic)
key = os.environ["GEMINI_API_KEY"]
# GEMINI_MODEL khaali ("") ho to ignore; warna list mein pehle wahi, phir fallback (404/429 par agla model)
models = [m for m in [os.environ.get("GEMINI_MODEL", "").strip(), "gemini-3.8-flash", "gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"] if m]
def call(model, search):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    if search: body["tools"] = [{"google_search": {}}]
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    return "".join(p.get("text", "") for p in r["candidates"][0]["content"].get("parts", []))
text, used_search = "", False
for model in models:
    for search in (True, False):
        try: text = call(model, search); used_search = search; print("model used:", model, "search:", search); break
        except urllib.error.HTTPError as e:
            print("gemini error", model, "search" if search else "no-search", e.code, e.read()[:700])
            if e.code == 404: break                 # model hi nahi hai -> agla model
            time.sleep(3)                           # 429 par pehle bina-search wali try, phir agla model
        except Exception as e: print("gemini error", model, e); time.sleep(5)
    if text: break
if text and not used_search: text += "\n#source: (Google search nahi chala - facts khud verify karo)"
import re
TAGRE = re.compile(r"\[\s*([a-zA-Z_]+)\s*(?::\s*([a-zA-Z_]+))?\s*\]\s*(.+)$")
keep = []
for l in text.splitlines():
    l = re.sub(r"[*`]", "", l).strip(); l = re.sub(r"^(?:[-•]|\d+[.)])\s+", "", l)   # markdown/bullet/number hatao
    m = TAGRE.search(l)
    if l.startswith("#"): keep.append(l.lstrip("# ").join(["#", ""]) if not re.match(r"#\s*\w+\s*:", l) else "#" + l.lstrip("# "))
    elif m and m.start() < 6: keep.append(f"[{m.group(1).lower()}{':' + m.group(2).lower() if m.group(2) else ''}] {m.group(3)}")
if sum(l.startswith("[") for l in keep) < 8:
    open("gemini_raw.txt", "w", encoding="utf-8").write(text); print("--- RAW (pehle 1500 akshar) ---\n" + text[:1500]); sys.exit("Gemini output unusable, upar RAW dekho")
open("tagged.txt", "w", encoding="utf-8").write("\n".join(keep) + "\n"); open("topic.txt", "w", encoding="utf-8").write(topic)
print("tagged.txt written")
