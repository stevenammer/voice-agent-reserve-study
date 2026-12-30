"""Rule-based reading of a partial caller utterance: words so far -> intent or None. No AI. Written before the pairs."""
import re
DAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|tonight|weekend"
PARTS = "morning|afternoon|evening|night"
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"
PLACES = "orlando|vegas|branson|gatlinburg|myrtle|williamsburg|daytona|cancun|hawaii"
NEG = r"\b(can't|cannot|can not|don't|not|no|never|won't|isn't|doesn't|nothing)\b"
RULES = [  # (pattern, intent) checked in order inside one clause
    (r"stop call|take me off|do not call|don't call( me)?( again| anymore|$)|remove my", "dnc"),
    (r"real person|a human|supervisor|are you a (robot|computer|recording)", "human"),
    (r"call( me)? back|another time|call( me)? (later|next)", "callback"),
    (r"(talk|check|speak|ask).*(wife|husband|partner|spouse)|need my (wife|husband)", "need_spouse"),
    (r"(wife|husband|partner|spouse).*(said yes|is fine|is in|loves|agrees|wants to)", "spouse_ok"),
    (r"presentation|timeshare|sales pitch|the tour", "q_presentation"),
    (r"how much|what('s| is) the (price|cost)|what does it cost", "q_price"),
    (r"too (much|expensive|high)|can't afford|cannot afford|that's a lot", "price_no"),
    (r"(price|that|cost) (is|sounds) (fine|good|okay|fair)|i can (do|afford) that", "price_ok"),
    (r"card", "card"),
    (r"say (that|it) again|repeat|didn't (hear|catch)|what was that|pardon", "repeat"),
    (r"not interested|no thanks|no thank you|i'll pass|we'll pass", "no_interest"),
    (r"i'm interested|we're interested|sounds (good|great|fun)|sign (me|us) up|let's do it", "interested"),
    (r"(busy|driving|at work|in a meeting)", "callback"),
]
def clause_intent(c, prior):
    neg = re.search(NEG, c) is not None
    for pat, name in RULES:
        if re.search(pat, c):
            if name == "card": return "card_no" if neg else "card_yes"
            if neg and name in ("interested", "price_ok", "spouse_ok"): return {"interested": "no_interest", "price_ok": "price_no", "spouse_ok": "need_spouse"}[name]
            if neg and name in ("price_no", "no_interest") and re.search(r"not (too|that) (much|expensive|high)|not not", c): return "price_ok"
            return name
    days, parts = re.findall(DAYS, c), re.findall(PARTS, c)
    if days or parts:
        day = days[-1] if days else (prior or {}).get("day")
        if neg:
            if re.search(r"at all|any (time|day)|whole day", c) or not parts: return "other_day"
            swap = {"morning": "afternoon", "afternoon": "evening", "evening": "morning", "night": "morning"}
            return f"time:{day}_{swap[parts[-1]]}" if day else None
        return f"time:{day}_{parts[-1]}" if day and parts else (f"time:{day}" if day else None)
    places = re.findall(PLACES, c)
    if places: return "other_place" if neg else f"place:{places[-1]}"
    months = re.findall(r"\b(" + MONTHS + r")\b", c)
    if months: return "other_month" if neg else f"month:{months[-1]}"
    n = re.search(r"\b(two|three|four|five|six|seven|eight)\b (of us|people|adults|kids)", c)
    if n: return f"party:{n.group(1)}"
    if re.fullmatch(r"\W*(yes|yeah|yep|sure|okay|ok)( please)?\W*", c): return "yes"
    if re.fullmatch(r"\W*(no|nope|nah)\W*", c): return "no"
    return None
def guess(words):
    """Latest clause with a reading wins; a day mentioned earlier carries into a later 'morning'."""
    text = " ".join(words).lower()
    intent, day = None, None
    for c in re.split(r"[.?!;]|\.\.\.|\bbut\b|\bactually\b", text):
        c = c.strip(" ,")
        if not c: continue
        got = clause_intent(c, {"day": day})
        d = re.findall(DAYS, c)
        if d: day = d[-1]
        if got: intent = got
    return intent
