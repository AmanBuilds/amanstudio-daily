#!/usr/bin/env python3
"""Free Hindi voice. usage: python tts_edge.py script.txt voice.mp3
env: EDGE_VOICE (default hi-IN-MadhurNeural = male; hi-IN-SwaraNeural = female), EDGE_RATE (+0%), EDGE_PITCH (+0Hz; try -8Hz for deeper)"""
import asyncio, os, sys, time, edge_tts
src, out = sys.argv[1], sys.argv[2]
text = " ".join(l.strip() for l in open(src, encoding="utf-8") if l.strip())
async def go():
    await edge_tts.Communicate(text, os.environ.get("EDGE_VOICE", "hi-IN-MadhurNeural"), rate=os.environ.get("EDGE_RATE", "+0%"), pitch=os.environ.get("EDGE_PITCH", "+0Hz")).save(out)
for i in range(4):
    try:
        asyncio.run(go())
        if os.path.getsize(out) > 5000: print("voice ok", out); sys.exit(0)
    except Exception as e: print("tts retry", i + 1, e)
    time.sleep(6 * (i + 1))
sys.exit("TTS failed (edge-tts blocked/offline?). Fallback: put an ElevenLabs mp3 in the repo as voice.mp3 and run with manual_voice=true")
