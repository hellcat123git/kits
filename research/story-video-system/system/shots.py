"""The shot plan for "The Number". Edit this file to re-direct the video; nothing else needs to change.

shot(at, set, note, cast, cam, num)
  at    (line id, word index): the cut lands just before that word, so it follows any new voice take
  note  what the viewer must understand from this shot (the reviewer checks the frame against it)
  cast  who -> a(x, y, face, action, emotion, **extra). face: 0 = to camera, 90 = screen right, -90 = screen left
  cam   c(size, subjects, angle, ...). size: ecu, close, medium, cowboy, full, wide
Screen direction rule: Leo stays screen-left and Mum screen-right whenever they share a shot.
"""

SHOTS = []
GOLD, RED, GREEN, BLUE = "#ffd23f", "#ff5a4a", "#6cf09a", "#9fd0ff"


def a(x, y, face=0, action="idle", emo="calm", **extra):
    return {"x": x, "y": y, "face": face, "act": action, "emo": emo, **extra}


def c(size, on, angle=0, **extra):
    return {"size": size, "on": on if isinstance(on, list) else [on], "angle": angle, **extra}


def shot(at, set_, note, cast, cam, num=None):
    SHOTS.append({"at": list(at), "set": set_, "note": note, "cast": cast, "cam": cam, "num": num or {}})


# kitchen positions
def leo_seat(emo="calm", **e): return a(-0.92, 0.05, 65, "sit", emo, **e)
def mum_table(emo="happy", action="idle", **e): return a(0.55, 0.62, -35, action, emo, **e)
def m(v, col=GOLD): return {"mum": [v, col]}


# ---- the hook
shot(("a1", 0), "kitchen", "Ordinary morning: a boy at breakfast, his mum by the table", {"leo": leo_seat("sleepy"), "mum": mum_table()}, c("wide", ["leo", "mum"], 8, move="push"))
shot(("a1", 7), "kitchen", "A number appears over mum's head", {"leo": leo_seat("shock"), "mum": mum_table()}, c("medium", "mum", -12, headroom=0.35), m("11"))
shot(("a2", 0), "kitchen", "Eleven. Hold on the number", {"mum": mum_table()}, c("close", "mum", -34, headroom=0.3, move="push"), m("11"))
shot(("a3", 0), "kitchen", "Mum is cheerful and has no idea", {"mum": mum_table("happy", "explain"), "leo": leo_seat("shock")}, c("medium", "mum", -22), m("11"))
shot(("a4", 0), "kitchen", "Leo is unsettled, staring up at it", {"leo": leo_seat("worry", lookup=0.5), "mum": mum_table("calm")}, c("close", "leo", 28, move="push"))
shot(("a5", 0), "kitchen", "Mum teases him: hair", {"mum": mum_table("fun", "head"), "leo": leo_seat("flat")}, c("cowboy", ["leo", "mum"], 4), m("11"))
shot(("b1", 0), "kitchen", "Only Leo can see it", {"leo": leo_seat("worry")}, c("ecu", "leo", 30, move="push"))
shot(("b2", 0), "street", "Best friend Sam, waving", {"sam": a(0.6, 0, -15, "wave", "happy"), "leo": a(-0.75, 0.1, 40, "idle", "worry")}, c("cowboy", ["leo", "sam"], 6))
shot(("b2", 4), "street", "Sam has thousands", {"sam": a(0.6, 0, -15, "wave", "joy")}, c("medium", "sam", -10, headroom=0.35), {"sam": ["4,012", GREEN]})
shot(("b3", 0), "street", "The bus driver by the bus", {"driver": a(0.35, 0.2, -10, "wave", "flat")}, c("cowboy", "driver", 14))
shot(("b3", 3), "street", "The driver has one", {"driver": a(0.35, 0.2, -10, "wave", "flat")}, c("close", "driver", 8, headroom=0.4), {"driver": ["1", GOLD]})
shot(("b4", 0), "clinic", "The dentist, a little joke", {"dentist": a(0.35, 0.1, -10, "wave", "joy"), "leo": a(-0.9, 0.2, 50, "idle", "flat")}, c("cowboy", ["leo", "dentist"], -5))
shot(("b4", 2), "clinic", "The dentist has thirty eight", {"dentist": a(0.35, 0.1, -10, "wave", "joy")}, c("medium", "dentist", 10, headroom=0.35), {"dentist": ["38", GOLD]})
# ---- ten
shot(("c1", 0), "kitchen", "Leo walks out of the kitchen", {"leo": a(-0.2, -0.7, -90, "walk", "calm", to=[-2.0, -0.7]), "mum": mum_table("calm")}, c("wide", ["leo", "mum"], 0), m("11"))
shot(("c1", 7), "kitchen", "And walks back in; mum waves", {"leo": a(-2.0, -0.7, 90, "walk", "calm", to=[-0.9, -0.65]), "mum": mum_table("happy", "wave")}, c("medium", "mum", -16, headroom=0.35), m("11"))
shot(("c2", 0), "kitchen", "It dropped: ten", {"mum": mum_table("happy", "wave")}, c("close", "mum", -6, headroom=0.4, move="push"), m("10", RED))
shot(("c3", 0), "void", "Leo alone, working it out", {"leo": a(0, 0, 5, "chin", "worry")}, c("medium", "leo", 18, move="push"))
shot(("c4", 0), "void", "How many more times he will see her", {"leo": a(-0.7, 0, 45, "idle", "sad"), "mum": a(0.65, 0.1, -30, "wave", "happy")}, c("cowboy", ["leo", "mum"], 0, move="push", headroom=0.3), m("10"))
shot(("c5", 0), "kitchen", "Panic", {"leo": a(-0.5, -0.2, 8, "idle", "shock")}, c("medium", "leo", -12, move="push"))
shot(("c5", 5), "kitchen", "She is dying: his face", {"leo": a(-0.5, -0.2, 8, "idle", "cry")}, c("ecu", "leo", -8, move="push"))
# ---- hiding
shot(("d1", 0), "hall", "He passes mum without looking", {"leo": a(0.1, -0.1, -90, "walk", "firm", to=[-1.2, -0.1]), "mum": a(1.0, 0.35, -60, "idle", "worry")}, c("full", ["leo", "mum"], 8), m("10"))
shot(("d1", 7), "bedroom", "He shuts his eyes to her", {"leo": a(-0.2, 0, 10, "idle", "shut")}, c("close", "leo", 22))
shot(("d2", 0), "bedroom", "Eating alone in his room", {"leo": a(-0.75, 0.15, 30, "sit", "sad", seat=0.5, lookup=-0.6)}, c("full", "leo", -16, move="push"))
shot(("d2", 5), "hall", "Leaving before she wakes", {"leo": a(0.5, -0.1, -90, "walk", "sad", to=[-1.3, -0.1])}, c("wide", "leo", -14, mood="night"))
shot(("d2", 10), "bedroom", "A ghost in his own house", {"leo": a(-0.75, 0.15, 5, "sit", "sad", seat=0.5, lookup=-0.5)}, c("wide", "leo", 24, mood="night"))
shot(("d3", 0), "hall", "Mum at his door with a plate, hopeful", {"mum": a(0.15, -0.1, -100, "hold", "worry", prop="plate")}, c("cowboy", "mum", -28, headroom=0.3), m("10"))
shot(("d4", 0), "hall", "She sets the plate down by the closed door", {"mum": a(0.15, -0.1, -70, "idle", "sad", lookup=-0.7)}, c("full", "mum", 20, floorprop="plate", headroom=0.3), m("10"))
shot(("d5", 0), "bedroom", "Five days, number unchanged", {"leo": a(-0.2, 0, 0, "clasp", "flat")}, c("medium", "leo", -20, headroom=0.35), {"leo": ["DAY 5", BLUE]})
# ---- the doctor
shot(("e1", 0), "kitchen", "He breaks and begs", {"leo": a(-0.55, 0, 70, "clasp", "sad"), "mum": a(0.55, 0.15, -70, "idle", "shock")}, c("cowboy", ["leo", "mum"], 0, headroom=0.3), m("10", RED))
shot(("e1", 5), "kitchen", "Please see a doctor", {"leo": a(-0.55, 0, 70, "explain", "worry"), "mum": a(0.55, 0.15, -70, "idle", "worry")}, c("close", "leo", 34, move="push"))
shot(("e2", 0), "clinic", "At the doctor's, mum is baffled", {"mum": a(0.25, 0, -40, "shrug", "worry"), "leo": a(-0.9, 0.05, 45, "cross", "worry"), "doctor": a(1.35, 0.7, -25, "hold", "happy")}, c("cowboy", ["leo", "mum", "doctor"], 0), m("10"))
shot(("e2", 6), "clinic", "What is going on with you", {"mum": a(0.25, 0, -55, "explain", "worry")}, c("close", "mum", -28))
shot(("e3", 0), "clinic", "Results: perfect", {"doctor": a(0.4, 0.2, -20, "hold", "joy", prop="report")}, c("medium", "doctor", 8))
shot(("e3", 5), "clinic", "She will live to ninety, mum is pleased", {"mum": a(0, 0, -5, "shrug", "joy")}, c("medium", "mum", 0, headroom=0.25), m("10"))
shot(("e4", 0), "void", "So why ten?", {"leo": a(0, 0, -15, "chin", "worry", lookup=0.6)}, c("close", "leo", 26, move="push"))
# ---- the fridge
shot(("f1", 0), "kitchen", "Then he notices something", {"leo": a(0.2, 0.1, 25, "idle", "calm", lookup=0.2)}, c("cowboy", "leo", -22, move="push"))
shot(("f1", 5), "fridge", "The fridge, a letter on it", {}, c("wide", [], 0, at_point=[0, 0, 1.25], height=1.7, move="push"))
shot(("f2", 3), "fridge", "The acceptance letter, readable", {}, c("close", [], 0, at_point=[0, 0, 1.3], height=0.62, move="push"))
shot(("f2", 9), "kitchen", "It hits him: he leaves Sunday", {"leo": a(-0.2, 0, -8, "idle", "shock")}, c("close", "leo", 14, move="push"))
shot(("f3", 0), "kitchen", "Mum is staying right here", {"leo": a(-0.75, -0.25, 25, "idle", "calm"), "mum": a(0.75, 0.6, -20, "clasp", "calm")}, c("cowboy", ["leo", "mum"], -14, focus="mum", headroom=0.3))
shot(("f3", 4), "kitchen", "He is the one going", {"leo": a(-0.75, -0.25, 10, "idle", "sad")}, c("close", "leo", 6, move="push"))
# ---- the arithmetic
shot(("g1", 0), "porch", "Visits: he arrives, she waves", {"leo": a(-1.8, -0.2, 90, "walk", "happy", to=[-0.6, -0.1]), "mum": a(0.55, 0.1, -50, "wave", "happy")}, c("full", ["leo", "mum"], 0, headroom=0.35), m("9"))
shot(("g1", 1), "porch", "A hug at the door", {"leo": a(-0.14, -0.05, 90, "hug", "fun"), "mum": a(0.14, 0.05, -90, "hug", "joy")}, c("medium", ["leo", "mum"], 0, headroom=0.3), m("8"))
shot(("g2", 0), "porch", "Fewer visits: she waves alone", {"mum": a(0.4, 0.1, -10, "wave", "happy")}, c("full", "mum", -10, headroom=0.4), m("6"))
shot(("g2", 4), "porch", "Smaller, further away", {"mum": a(0.4, 0.1, -10, "clasp", "calm")}, c("wide", "mum", 12, headroom=0.5), m("4"))
shot(("g2", 6), "void", "Down to two", {"mum": a(0, 0, -5, "clasp", "sad")}, c("medium", "mum", 0, headroom=0.4, move="push"), m("2", RED))
shot(("g3", 0), "void", "Ten, and that is normal", {"leo": a(-0.65, -0.1, 30, "idle", "sad"), "mum": a(0.7, 0.7, -10, "clasp", "calm")}, c("cowboy", ["leo", "mum"], -8, headroom=0.3), m("10"))
shot(("g4", 0), "void", "The horrible part", {"leo": a(0, 0, 0, "idle", "cry", lookup=-0.4)}, c("ecu", "leo", 0, move="push"))
# ---- Sunday
shot(("h1", 0), "porch", "Leaving day, suitcase by the door", {"leo": a(-0.65, 0, 65, "idle", "sad"), "mum": a(0.6, 0.05, -65, "clasp", "happy")}, c("full", ["leo", "mum"], 0, headroom=0.3, floorprop="suitcase"), m("10"))
shot(("h1", 7), "porch", "What will you do on Sundays", {"leo": a(-0.65, 0, 65, "clasp", "worry"), "mum": a(0.6, 0.05, -65, "clasp", "calm")}, c("close", "leo", 36, move="push"))
shot(("h2", 0), "porch", "Mum tries to sound casual", {"mum": a(0.6, 0.05, -40, "chin", "calm", lookup=0.4)}, c("close", "mum", -30), m("10"))
shot(("h3", 0), "porch", "A light laugh", {"mum": a(0.6, 0.05, -40, "idle", "joy"), "leo": a(-0.65, 0, 65, "idle", "calm")}, c("medium", ["leo", "mum"], 0, headroom=0.3), m("10"))
shot(("h4", 0), "porch", "She is not joking: her eyes", {"mum": a(0.6, 0.05, -20, "clasp", "tearsmile", lookup=-0.3)}, c("ecu", "mum", -14, move="push"))
# ---- the rule
shot(("i1", 0), "dorm", "In his dorm, he decides", {"leo": a(0, 0, -10, "chin", "firm")}, c("medium", "leo", 20))
shot(("i1", 5), "dorm", "Every Sunday he calls", {"leo": a(0, 0, -10, "phone", "fun", prop="phone")}, c("close", "leo", -18, move="push"))
shot(("i2", 0), "kitchen", "Week one, mum cries on the phone", {"mum": a(0.4, 0.3, 0, "phone", "cry", prop="phone")}, c("close", "mum", 16, headroom=0.35), m("10"))
shot(("i2", 4), "kitchen", "Week nine, speaker for the neighbours", {"mum": a(0.3, 0.45, -5, "hold", "joy", prop="phone"), "sam": a(-0.9, 0.2, 50, "wave", "joy"), "driver": a(1.45, 0.25, -50, "wave", "happy")}, c("cowboy", ["sam", "mum", "driver"], 0, headroom=0.3), m("10"))
shot(("i3", 0), "porch", "He comes home for no reason", {"leo": a(-2.2, -0.2, 90, "walk", "happy", to=[-0.5, -0.1])}, c("full", "leo", 16))
shot(("i4", 0), "porch", "Mum: surprised and delighted", {"mum": a(0.5, 0.05, -55, "shrug", "shock"), "leo": a(-0.6, 0, 60, "wave", "joy")}, c("cowboy", ["leo", "mum"], 0, headroom=0.3), m("10"))
# ---- it goes up
shot(("j1", 0), "porch", "They hug", {"leo": a(-0.14, -0.05, 90, "hug", "tearsmile"), "mum": a(0.14, 0.05, -90, "hug", "tearsmile")}, c("medium", ["leo", "mum"], 6, headroom=0.35, move="push"), m("10"))
shot(("j1", 10), "porch", "The number goes up: her face, moved", {"mum": a(0.3, 0, -18, "clasp", "tearsmile")}, c("close", "mum", 8, headroom=0.45, move="push"), m("11", GREEN))
shot(("j2", 0), "porch", "Twelve", {"leo": a(-0.6, 0, 55, "idle", "joy"), "mum": a(0.5, 0.05, -45, "explain", "joy")}, c("medium", ["leo", "mum"], 0, headroom=0.35), m("12", GREEN))
shot(("j2", 1), "kitchen", "Forty: a full kitchen", {"leo": a(-0.75, 0.1, 45, "explain", "joy"), "mum": a(0.35, 0.55, -20, "wave", "joy"), "sam": a(1.35, 0.15, -55, "wave", "happy")}, c("cowboy", ["leo", "mum", "sam"], 4, headroom=0.35), m("40", GREEN))
shot(("j2", 2), "dorm", "Two hundred: she visits him", {"leo": a(-0.5, 0, 45, "explain", "joy"), "mum": a(0.5, 0.1, -40, "wave", "joy")}, c("cowboy", ["leo", "mum"], 0, headroom=0.35), m("200", GREEN))
shot(("j3", 0), "void", "Not a countdown", {"leo": a(0, 0, 0, "idle", "fun")}, c("medium", "leo", 20, move="push"))
shot(("j3", 5), "void", "A forecast", {"leo": a(-0.6, 0, 40, "idle", "happy"), "mum": a(0.6, 0.1, -35, "clasp", "happy")}, c("cowboy", ["leo", "mum"], 0, headroom=0.35), m("214", GREEN))
shot(("j4", 0), "void", "Forecasts can change", {"leo": a(-0.6, 0, 20, "wave", "joy"), "mum": a(0.6, 0.1, -20, "wave", "joy")}, c("full", ["leo", "mum"], 0, headroom=0.35), m("215", GREEN))
# ---- to you
shot(("k1", 0), "void", "Leo looks straight at the viewer", {"leo": a(0, 0, 0, "idle", "calm")}, c("medium", "leo", 0, move="push"))
shot(("k1", 7), "void", "Your number is unknown", {"leo": a(0, 0, 0, "point", "calm")}, c("medium", "leo", 28, headroom=0.45), {"leo": ["?", GOLD]})
shot(("k2", 0), "void", "Who will you call?", {"leo": a(0, 0, -8, "phone", "fun", prop="phone")}, c("close", "leo", 8, move="push"))
