"""Turns a PlantVillage class name into crop, condition and simple advice."""
import re

# (keywords in condition, type, advice). First match wins. General guidance only.
_ADVICE = [
    (("healthy",), "healthy", "The leaf looks healthy. Keep scouting every week, water at the root zone and keep the field free of weeds."),
    (("virus", "mosaic", "curl"), "viral", "Viruses cannot be cured. Remove and destroy infected plants, control whiteflies and aphids that spread them, and use virus-free seed or resistant varieties."),
    (("greening", "haunglongbing"), "bacterial", "Citrus greening has no cure. Remove infected trees, control the psyllid insect that spreads it, and plant certified disease-free saplings."),
    (("bacterial",), "bacterial", "Avoid working in the field when leaves are wet, remove infected leaves, rotate crops and ask your KVK about copper-based sprays."),
    (("mite",), "pest", "Spider mites thrive in hot, dry weather. Spray water under the leaves, avoid dusty conditions and ask your KVK about a suitable miticide or neem-based spray."),
    (("powdery",), "fungal", "Improve air flow by pruning and spacing, avoid overhead watering, and ask your KVK about sulphur-based or other recommended fungicides."),
    (("scab", "rust", "blight", "rot", "spot", "mold", "esca", "measles", "scorch"), "fungal",
     "Remove and destroy infected leaves, avoid overhead watering, rotate crops and keep plants well spaced. Ask your KVK which fungicide is recommended and when to spray."),
]
_DEFAULT = ("unknown", "Ask your local Krishi Vigyan Kendra (KVK) or agriculture officer to confirm the problem before spraying anything.")

def parse(class_name):
    crop, _, cond = class_name.partition("___")
    clean = lambda s: re.sub(r"\s+", " ", s.replace("_", " ")).strip()
    crop, cond = clean(crop.split("(")[0].replace(",", "")), clean(cond)
    return crop, cond or "Unknown"

def describe(class_name):
    crop, cond = parse(class_name)
    low = cond.lower()
    for keys, kind, text in _ADVICE:
        if any(k in low for k in keys):
            return dict(crop=crop, condition=cond, kind=kind, advice=text, healthy=(kind == "healthy"))
    return dict(crop=crop, condition=cond, kind=_DEFAULT[0], advice=_DEFAULT[1], healthy=False)
