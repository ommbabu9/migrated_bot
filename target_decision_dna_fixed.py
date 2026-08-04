import re

f="option_bot/archive/2026-05-22/paper_live.log"

cases=[
    ("10:56:33","STRONG"),
    ("14:00:34","STRONG"),
    ("11:27:40","MEDIUM"),
    ("10:08:25","MEDIUM"),
    ("10:38:31","WEAK")
]

with open(f,encoding="utf-8",errors="ignore") as fp:
    lines=fp.readlines()

for target_time,label in cases:

    print("\n" + "="*110)
    print("TARGET:", target_time)
    print("KNOWN RESULT:", label)
    print("="*110)

    idx=None

    # find target
    for i,l in enumerate(lines):

        if (
            target_time in l
            and
            "TARGET HIT" in l
        ):
            idx=i
            break

    if idx is None:
        print("TARGET NOT FOUND ❌")
        continue

    # ======================
    # FIND SIDE (FIXED)
    # ======================

    side=None
    entry_line=None

    for j in range(idx, max(idx-300,0), -1):

        if "ENTRY REGISTERED" in lines[j]:

            entry_line=lines[j].strip()

            if "CE" in lines[j]:
                side="UP"

            elif "PE" in lines[j]:
                side="DOWN"

            break

    print("\n=== TARGET EXIT ===")

    for x in range(max(0,idx-5), idx+1):

        if any(k in lines[x] for k in [
            "[DATA]",
            "[DEBUG]",
            "TARGET HIT"
        ]):
            print(lines[x].strip())

    print("\nENTRY SIDE:", side)

    if entry_line:
        print("ENTRY:", entry_line)
    else:
        print("ENTRY NOT FOUND ❌")
        continue

    # ======================
    # LAST 3 CANDLE DNA
    # ======================

    print("\n=== LAST 3 CANDLE DNA ===")

    candles=[]

    for x in range(max(0,idx-80), idx+1):

        if "[DATA]" in lines[x]:

            m=re.search(
                r'O:([-0-9.]+).*H:([-0-9.]+).*L:([-0-9.]+).*C:([-0-9.]+).*FLOW:([-0-9.]+)',
                lines[x]
            )

            if m:

                candles.append({
                    "o":float(m.group(1)),
                    "h":float(m.group(2)),
                    "l":float(m.group(3)),
                    "c":float(m.group(4)),
                    "flow":float(m.group(5)),
                    "raw":lines[x].strip()
                })

    candles=candles[-3:]

    for c in candles:
        print(c["raw"])

    same_flow=0
    flip_flow=0
    hh=0
    hl=0
    lh=0
    ll=0

    for k in range(1,len(candles)):

        prev=candles[k-1]
        cur=candles[k]

        # FLOW
        if side=="UP":

            if cur["flow"] > 0:
                same_flow += 1
            else:
                flip_flow += 1

            if cur["h"] > prev["h"]:
                hh += 1

            if cur["l"] > prev["l"]:
                hl += 1

        elif side=="DOWN":

            if cur["flow"] < 0:
                same_flow += 1
            else:
                flip_flow += 1

            if cur["h"] < prev["h"]:
                lh += 1

            if cur["l"] < prev["l"]:
                ll += 1

    print("\n=== TARGET DECISION DNA ===")
    print("FLOW SAME :", same_flow)
    print("FLOW FLIP :", flip_flow)

    if side=="UP":
        print("HIGHER HIGH :", hh)
        print("HIGHER LOW  :", hl)

    elif side=="DOWN":
        print("LOWER HIGH :", lh)
        print("LOWER LOW  :", ll)

