# Gemini prompt (ek hi prompt)
Auto mode: gemini_script.py isi file ko padhta hai. Manual mode: "PROMPT" wali line ke neeche ka poora text Gemini mein paste karo, {TOPIC} badal do, jawab ko `tagged.txt` mein save karo.
=====PROMPT=====
Tum ek Hindi YouTube Shorts story-writer ho (mystery / history / "kaise hua" style, ~77 second).
TOPIC: {TOPIC}

STEP 1 - FACTS: Google search se is topic ke 6-8 pakke facts nikalo (saal, naam, jagah, sankhya). Sirf wahi facts use karo jo kam se kam 2 bharose-layak sources mein milein. Jahan sources alag-alag kahein, "lagbhag" ya "kaha jaata hai" likho. Koi fact apni taraf se mat gadho.

STEP 2 - SCRIPT: Devanagari Hindi mein ~200 shabd (180 se 220), 14 se 18 lines.
- Line 1 = HOOK: sabse chaunkane wala sach ya sawal, seedha. "Aaj hum bataenge" jaisi bhoomika nahi.
- Beech mein: ek ke baad ek twist, har line mein ek nayi jaankari; chhote vakya (8-16 shabd).
- Aakhri line = loop ending: hook ki line ko ghuma kar dohrao ya jawab do, taaki video dobara shuru hone ka mann kare.
- Sankhya aur saal SHABDON mein likho (jaise "अठारह सौ उनसठ"), digits kabhi nahi. Brand/English naam Devanagari mein.
- Har line EK hi vakya ho, jo sirf "।" ya "?" par khatam ho. Poore text mein "." "!" "…" ":" ";" kahin nahi (decimal bhi shabdon mein).
- Tragedy ho to tone respectful; koi gore nahi, peedit ka mazaak nahi.

STEP 3 - SCENE TAGS: har line ke shuru mein menu se ek tag lagao: [scene] ya [scene:variant]. Sirf yahi tags (menu ke bahar ka tag mana hai):
fort:crane fort:wall fort:dig | stone:orbit stone:bands stone:link stone:dark stone:sound stone:finale | savants savants:champollion savants:coptic | port:load port:surrender | museum museum:race | cartouche:two cartouche:young | office:burst office:calendar office:faint | street:run | academie | valley:day valley:dusk valley:night valley:nightwalk | dig | door door:peek | stairs | chamber:goldin chamber:goldout chamber:mask chamber:treasure chamber:wall | camp | press | hotel hotel:close | study:doyle study:oldcarter | lab
Hint (naam se andaza): fort/port/valley/camp/dig = bahar ki jagah; stone/cartouche/chamber/mask = khazana ya patthar par close-up; savants/academie/study/lab/office/museum = log ya kamra; press = akhbaar; street:run = bhaagdaud; door/stairs = andar jaane ka raasta.
Tag-niyam: topic ke matlab se sabse kareeb scene chuno; kam se kam 6 alag scene use karo; ek hi tag lagataar 2 baar se zyada nahi; pehli line ke liye wide/establishing scene (valley, fort, port, camp); sabse bada reveal wali line ke liye close-up (stone, chamber:mask, cartouche, office:burst).

OUTPUT FORMAT (bilkul yahi, kuch aur nahi, koi markdown nahi):
#title: <Hinglish YouTube title, 70 akshar se kam>
#mood: mystery   (ya tension ya sad)
#ambience: room, wind   (room, wind mein se chuno)
#source: <url ya site ka naam>
#source: <url ya site ka naam>
[tag] Hindi vakya।
[tag] Hindi vakya?
...
