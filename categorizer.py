# categorizer.py — AI keyword-based issue classification
KEYWORDS = {
    "🕳️ Pothole":     ["pothole","road damage","road crack","broken road","road hole","bumpy","uneven road","road repair","asphalt"],
    "💡 Streetlight": ["streetlight","street light","lamp","no light","dark road","dark street","bulb","lighting","light broken","light out"],
    "🗑️ Garbage":     ["garbage","trash","waste","dumping","litter","dirty","filth","rubbish","stench","smell","odor","sanitation"],
    "💧 Water":        ["water","pipe","leak","flood","drain","drainage","clogged","sewage","puddle","waterlog","burst pipe","tap"],
    "🏗️ Road":         ["road","footpath","pavement","sidewalk","construction","broken bridge","flyover","underpass"],
    "🌳 Parks":        ["park","garden","tree","bench","playground","grass","greenery"],
}
DEFAULT = "📋 General"

def categorize(text):
    t = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in t) for cat, kws in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else DEFAULT
