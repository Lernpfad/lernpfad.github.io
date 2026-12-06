import re
def bare(t):
    t = re.sub(r"\([^)]*\)", "", t)
    t = re.sub(r"\s*\+\s*[ADGN]\b", "", t)
    t = re.sub(r"^(der|die|das)\s+", "", t.strip(), flags=re.I)
    t = re.sub(r"\b(etw\.|jdn\.|jdm\.|etwas|jemanden|jemandem|sich)\s+", "", t)
    t = re.sub(r"\s+(von|an|auf|für|über|mit|in|um|bei|aus|gegen|zu)$", "", t.strip())
    return t.strip().lower()
