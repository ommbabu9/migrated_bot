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

    print("\n=== TARGET EXIT ===")

    for x in range(max(0,idx-6), idx+1):

        if any(k in lines[x] for k in [
            "[DATA]",
            "[DEBUG]",
            "TARGET HIT",
            "ENTRY REGISTERED"
        ]):
            print(lines[x].strip())

    print("\n=== LAST 3 CANDLE STABILITY ===")

    data_lines=[]

    for x in range(max(0,idx-50), idx):

        if "[DATA]" in lines[x]:
            data_lines.append(lines[x])

    data_lines=data_lines[-3:]

    same_flow=0
    flip_flow=0
    hh=0
    hl=0
    ll=0
    lh=0

    prev_h=None
    prev_l=None
    prev_c=None
    side=None

    for x in range(max(0,idx-20),idx):

        if "ENTRY REGISTERED" in lines[x]:
            if "CE" in lines[x]:
                side="UP"
            elif "PE" in lines[x]:
                side="DOWN"

    print("SIDE:", side)
    print()

    for d in data_lines:

        print(d.strip())

        m=re.search(
            r'H:([-0-9.]+).*L:([-0-9.]+).*C:([-0-9.]+).*FLOW:([-0-9.]+)',
            d
        )

        if not m:
            continue

        h=float(m.group(1))
        l=float(m.group(2))
        c=float(m.group(3))
        flow=float(m.group(4))

        if side=="UP":

            if flow > 0:
                same_flow += 1
            else:
                flip_flow += 1

            if prev_h is not None:
                if h > prev_h:
                    hh += 1
                if l > prev_l:
                    hl += 1

        elif side=="DOWN":

            if flow < 0:
                same_flow += 1
            else:
                flip_flow += 1

            if prev_h is not None:
                if h < prev_h:
                    lh += 1
                if l < prev_l:
                    ll += 1

        prev_h=h
        prev_l=l
        prev_c=c

    print("\n=== TARGET DECISION DNA ===")
    print("FLOW SAME :", same_flow)
    print("FLOW FLIP :", flip_flow)

    if side=="UP":
        print("HIGHER HIGH :", hh)
        print("HIGHER LOW  :", hl)
    else:
        print("LOWER HIGH :", lh)
        print("LOWER LOW  :", ll)

