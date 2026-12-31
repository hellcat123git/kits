"""The script of "The Number". Each row: id, speaker, pause after (s), text."""
import json
ROWS = """
a1|narrator|0.25|You wake up, and there is a number floating over your mother's head.
a2|narrator|0.55|Eleven.
a3|mum|0.3|Morning, sleepyhead. Why are you staring at me?
a4|leo|0.25|Mum... what is that on your head?
a5|mum|0.45|Hair, Leo. It's called hair.
b1|narrator|0.3|She can't see it. Nobody can. Just you.
b2|narrator|0.2|Your best friend Sam? Four thousand and twelve.
b3|narrator|0.2|The bus driver? One.
b4|narrator|0.45|Your dentist? Thirty eight. Which honestly feels like a lot.
c1|narrator|0.25|Then you walk out of the kitchen... and walk back in.
c2|narrator|0.6|Ten.
c3|narrator|0.3|It isn't a clock. It's a count.
c4|narrator|0.6|It's how many more times you will ever see that person.
c5|leo|0.5|Ten? No. No, no, no. She's dying.
d1|narrator|0.3|So you do the only logical thing. You stop looking at her.
d2|narrator|0.45|You eat in your room. You leave before she wakes. You become a ghost in your own house.
d3|mum|0.35|Leo? I made your favourite.
d4|mum|0.6|Okay. I'll just leave it by the door.
d5|narrator|0.45|It works. For five whole days, the number doesn't move.
e1|narrator|0.25|On day six, you break. You beg her to see a doctor.
e2|mum|0.3|Leo, I have never felt better. What is going on with you?
e3|narrator|0.25|The results come back. Perfect. That woman is going to live to ninety.
e4|narrator|0.7|So why... ten?
f1|narrator|0.3|And then you see it. On the fridge.
f2|narrator|0.25|Your acceptance letter. A city nine hundred miles away. You leave on Sunday.
f3|narrator|0.7|She isn't going anywhere. You are.
g1|narrator|0.25|Christmas. A birthday, if work allows.
g2|narrator|0.3|Two visits a year. Then one. Then one every other year.
g3|narrator|0.35|Ten. And that's not a tragedy. That's just normal.
g4|narrator|0.8|That's the horrible part. It's completely normal.
h1|leo|0.4|Mum. What will you do on Sundays? After I'm gone.
h2|mum|0.35|Oh. I don't know. Wait by the phone, probably.
h3|mum|0.5|I'm joking.
h4|narrator|0.7|She isn't.
i1|narrator|0.3|So you make one rule. Every Sunday, you call.
i2|narrator|0.25|Week one, she cries. Week nine, she puts you on speaker so the neighbours can hear.
i3|narrator|0.3|Month four, you come home for no reason at all.
i4|mum|0.4|You're home? It's a Tuesday!
j1|narrator|0.35|And above her head, for the first time, the number goes up.
j2|narrator|0.6|Twelve. Forty. Two hundred.
j3|narrator|0.45|It was never a countdown. It was a forecast.
j4|narrator|0.9|And forecasts can change.
k1|narrator|0.45|The only difference between you and Leo, is that you can't see your number.
k2|narrator|1.0|So. Who are you going to call?
"""
rows = [r.split("|") for r in ROWS.strip().splitlines()]
json.dump([{"id": i, "who": w, "gap": float(g), "text": t} for i, w, g, t in rows], open("script.json", "w"), indent=0)
print(len(rows), "lines,", sum(len(r[3].split()) for r in rows), "words")
