# AmanStudio roz ka video (bina Claude ke)

## Roz ka routine (3 step)
1. GitHub repo -> **Actions** -> **amanstudio-daily** -> **Run workflow** -> topic likho (khaali chhodo to `topics.txt` se aa jayega).
2. Intezaar (~1-2 ghante). Video + title + sources **Telegram** par aa jayenge. Fail hua to "Render fail hua" ka link aayega.
3. Sources dekh kar facts check karo, phir YouTube par upload karo.

## Ek baar ka setup
1. Is poore folder ko naye GitHub repo mein daalo (**public repo rakho**: private mein free minutes khatam ho sakte hain, ek video ~60-90 min leta hai).
2. Repo -> Settings -> Secrets and variables -> Actions -> Secrets: `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (krazoo-ai wale hi chalenge). Chaho to Variables mein `GEMINI_MODEL` (default `gemini-2.5-flash`).
3. Roz apne aap chalana ho to `daily.yml` mein `schedule:` ke `#` hata do.

## Files
- `gemini_prompt.md` - Gemini ka ek prompt (facts + sources -> ~200 shabd Hindi script + scene tags).
- `gemini_script.py` - prompt ko Gemini API se chalata hai -> `tagged.txt`.
- `auto_director.py` - `[scene:variant] vakya` -> `script.txt` + `director.json` (crossfade ke saath).
- `tts_edge.py` - free Hindi awaaz (`EDGE_VOICE`, `EDGE_PITCH=-8Hz` se gehri awaaz).
- `engine/` - renderer + scenes. `daily.yml` - poora pipeline.

## Manual mode (Gemini ya ElevenLabs khud use karna ho)
- Script: `gemini_prompt.md` ka `=====PROMPT=====` ke neeche wala text Gemini app mein paste -> jawab `tagged.txt` mein save -> workflow mein `manual_script` = true.
- Awaaz: ElevenLabs mp3 ko `voice.mp3` naam se repo mein daalo -> `manual_voice` = true.

## Dhyan rakhne wali baatein
- **Pehli run mein chhote fix lag sakte hain** (workflow abhi test nahi hua, sirf scripts/YAML local check hue). Error aaye to log ka aakhri hissa naye chat mein bhejo.
- Scenes abhi sirf Egypt/Rosetta ke hain (fort, stone, chamber, port...). Doosre topic par Gemini sabse kareeb scene chunega, par match kamzor hoga. Naye topic ke liye naye scenes ya AI background (TODO 6) chahiye.
- `edge-tts` kabhi GitHub ke IP par fail ho sakta hai; tab ElevenLabs mp3 + `manual_voice`.
- Script mein "." "!" nahi hone chahiye (sentence split bigadta hai); prompt mein yahi likha hai. Word count 150-260 se bahar ho to warning aati hai.
