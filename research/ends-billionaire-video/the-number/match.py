"""How well a blind description of a take fits the director's note. direction = [wanted feelings, intensity]."""
NEAR = {"curious": "curious surprised", "ominous": "serious tense", "warm": "warm happy tender", "playful": "amused happy warm excited", "puzzled": "curious surprised worried",
        "dry": "neutral serious amused", "amused": "amused happy", "secretive": "serious curious tense neutral", "light": "warm amused happy", "deadpan": "neutral serious", "joking": "amused happy",
        "quiet": "tender sad neutral serious", "serious": "serious neutral", "scared": "scared worried tense", "wry": "amused neutral serious", "sad": "sad tender worried", "gentle": "tender warm",
        "hopeful": "warm happy tender", "calm": "neutral warm serious", "urgent": "tense worried excited", "worried": "worried tense", "relieved": "happy warm excited", "suspense": "tense serious curious",
        "realising": "sad surprised serious", "matter": "neutral serious", "vulnerable": "tender sad worried", "casual": "neutral warm", "wistful": "sad tender", "laughing": "amused happy",
        "tender": "tender warm sad", "determined": "serious warm excited", "surprised": "surprised excited happy", "delighted": "happy excited surprised", "moved": "tender warm happy",
        "joyful": "happy excited", "building": "excited happy", "sincere": "warm tender serious", "direct": "serious warm neutral"}
GOOD = 9.0
def score(heard, direction):
    words, level = direction[0].replace(",", "").split(), direction[1]
    ok = {e for w in words for e in NEAR.get(w, "").split()}
    emotion = str(heard.get("emotion", "")).lower()
    return int(heard["natural"]) + (4 if emotion in ok else 0) - 2.5 * abs(int(heard["intensity"]) - level)
