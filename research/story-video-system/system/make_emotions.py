"""One hand-directed emotion vector per line. Order: happy, angry, sad, afraid, disgusted, melancholic, surprised, calm.
Values stay low on purpose: the last cut's complaint was emotion that was either missing or overdone."""
import json
def v(h=0, a=0, s=0, f=0, d=0, m=0, su=0, c=0): return [h, a, s, f, d, m, su, c]
E = {
 "a1": v(su=.3, c=.4), "a2": v(f=.3, m=.2, c=.3), "a3": v(h=.6, c=.2), "a4": v(su=.45, f=.25), "a5": v(h=.45, c=.3),
 "b1": v(f=.2, c=.55), "b2": v(h=.4, c=.3), "b3": v(c=.7), "b4": v(h=.45, c=.25),
 "c1": v(c=.6, su=.15), "c2": v(su=.3, f=.35), "c3": v(c=.7, m=.15), "c4": v(m=.4, c=.4), "c5": v(f=.7, s=.2),
 "d1": v(c=.5, h=.2), "d2": v(s=.3, m=.4), "d3": v(h=.4, c=.4), "d4": v(s=.45, c=.3), "d5": v(c=.5, h=.2),
 "e1": v(f=.35, su=.15), "e2": v(f=.4, s=.2), "e3": v(h=.55, c=.2), "e4": v(su=.3, c=.4),
 "f1": v(c=.5, f=.2), "f2": v(c=.5, m=.3), "f3": v(s=.35, m=.35),
 "g1": v(m=.35, c=.45), "g2": v(m=.5, s=.2), "g3": v(s=.3, c=.45), "g4": v(s=.4, m=.35),
 "h1": v(s=.3, f=.3), "h2": v(m=.4, c=.35), "h3": v(h=.5), "h4": v(s=.4, c=.4),
 "i1": v(h=.35, c=.4), "i2": v(h=.55), "i3": v(h=.5, c=.2), "i4": v(su=.6, h=.5),
 "j1": v(h=.35, su=.25, c=.3), "j2": v(h=.65, su=.2), "j3": v(h=.25, c=.55), "j4": v(h=.45, c=.3),
 "k1": v(c=.65, m=.15), "k2": v(c=.6, h=.2),
}
json.dump(E, open("emotions.json", "w"), indent=0); print(len(E), "lines")
