import json, urllib.request, time, os
from datetime import datetime

T = os.environ.get("TELEGRAM_TOKEN", "")
A = os.environ.get("ANTHROPIC_KEY", "")

def send(c, t):
    d = json.dumps({"chat_id": c, "text": t}).encode()
    urllib.request.urlopen(
        urllib.request.Request(
            "https://api.telegram.org/bot" + T + "/sendMessage",
            data=d,
            headers={"Content-Type": "application/json"}
        ), timeout=10
    )

def claude():
    d = json.dumps({
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 400,
        "system": "Expert Nifty ICT trader. JSON only. Give: structure,phase,bias,signal,strike,entry,sl,t1,t2,t3,confidence,reason",
        "messages": [{"role": "user", "content": "Time:" + datetime.now().strftime("%H:%M") + " Nifty ICT analysis karo"}]
    }).encode()
    r = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(
                "https://api.anthropic.com/v1/messages",
                data=d,
                headers={
                    "x-api-key": A,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                }
            ), timeout=30
        ).read()
    )
    t = r["content"][0]["text"].strip()
    if chr(96)*3 in t:
        t = t.split(chr(96)*3)[1][4:]
    return json.loads(t)

print("Bot ready!")
last = 0

while True:
    try:
        r = json.loads(
            urllib.request.urlopen(
                "https://api.telegram.org/bot" + T + "/getUpdates?offset=" + str(last+1) + "&timeout=30",
                timeout=35
            ).read()
        )
        for u in r.get("result", []):
            last = u["update_id"]
            m = u.get("message", {})
            c = m.get("chat", {}).get("id")
            t = m.get("text", "")
            if not c:
                continue
            print("Command: " + str(t))
            if "/start" in t:
                send(c, "Nifty ICT Bot!\n\n/analyze - Full Analysis\n/status - Market Status")
            elif "/analyze" in t:
                send(c, "30 sec wait karo...")
                j = claude()
                sig = j.get("signal", "WAIT")
                if "PE" in sig:
                    d2 = "BEARISH - PUT LO"
                elif "CE" in sig:
                    d2 = "BULLISH - CALL LO"
                else:
                    d2 = "WAIT - Koi trade nahi"
                send(c,
                    "NIFTY ICT ANALYSIS\n"
                    "Time: " + datetime.now().strftime("%I:%M %p") + "\n"
                    "--------------------\n"
                    "Structure: " + str(j.get("structure")) + "\n"
                    "Phase: " + str(j.get("phase")) + "\n"
                    "Bias: " + str(j.get("bias")) + "\n"
                    "--------------------\n"
                    "SIGNAL: " + d2 + "\n"
                    "Strike: " + str(j.get("strike")) + "\n"
                    "Entry: " + str(j.get("entry")) + "\n"
                    "SL: " + str(j.get("sl")) + "\n"
                    "T1: " + str(j.get("t1")) + " - 40% exit\n"
                    "T2: " + str(j.get("t2")) + " - 40% exit\n"
                    "T3: " + str(j.get("t3")) + " - 20% trail\n"
                    "--------------------\n"
                    "Confidence: " + str(j.get("confidence")) + "%\n"
                    "Reason: " + str(j.get("reason")) + "\n\n"
                    "Manually execute karo!"
                )
            elif "/status" in t:
                h = datetime.now().hour * 60 + datetime.now().minute
                if h < 585:
                    p = "Accumulation 9:15-9:45"
                elif h < 630:
                    p = "Manipulation 9:45-10:30"
                elif h < 840:
                    p = "Distribution 10:30-2:00"
                else:
                    p = "Power Hour 2:00-3:30"
                send(c,
                    "Phase: " + p + "\n"
                    "Time: " + datetime.now().strftime("%I:%M %p")
                )
    except Exception as e:
        print("Error: " + str(e))
        time.sleep(5)
