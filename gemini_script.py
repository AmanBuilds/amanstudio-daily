#!/usr/bin/env python3
"""usage: python gemini_script.py "topic"  (empty topic -> picks a line from topics.txt by day of year)  -> tagged.txt
env: GEMINI_API_KEY (required), GEMINI_MODEL (default gemini-2.5-flash)"""
import datetime, json, os, sys, time, urllib.error, urllib.request
topic = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
if not topic:
    L = [l.strip() for l in open("topics.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
    topic = L[datetime.date.today().timetuple().tm_yday % len(L)]
print("TOPIC:", topic)
prompt = open("gemini_prompt.md", encoding="utf-8").read().split("=====PROMPT=====")[1].replace("{TOPIC}", topic)
model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"); key = os.environ["GEMINI_API_KEY"]
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
def call(search):
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.8}}
    if search: body["tools"] = [{"google_search": {}}]
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    return "".join(p.get("text", "") for p in r["candidates"][0]["content"].get("parts", []))
text = ""
for i in range(5):
    try: text = call(search=(i < 3)); break
    except urllib.error.HTTPError as e: print("gemini error", e.code, e.read()[:200]); time.sleep(10 * (i + 1))
    except Exception as e: print("gemini error", e); time.sleep(10 * (i + 1))
keep = [l.strip() for l in text.splitlines() if l.strip().startswith(("#", "["))]
if sum(l.startswith("[") for l in keep) < 8:
    open("gemini_raw.txt", "w", encoding="utf-8").write(text); sys.exit("Gemini output unusable, see gemini_raw.txt")
open("tagged.txt", "w", encoding="utf-8").write("\n".join(keep) + "\n"); open("topic.txt", "w", encoding="utf-8").write(topic)
print("tagged.txt written")
