"""Loads the frozen tracker snapshot into one list of evidence records.

Every record has the same shape, so the critic can check any claim against
any kind of evidence with the same rules:

  id            stable id the answer must cite, e.g. "signal:#bulin47"
  kind          signal | rank | bridge | expression | conversation | community | movement | search | commercial
  layer         cultural | commercial | landscape | calendar | ranking
  title, text   what the record says
  theme         theme name (or None)
  worlds        subset of the six worlds
  relationship  the strongest relationship type this record can support
  verification  plain-language verification status, as recorded
  level         0 = placement/lead, 1 = traced/observed, 2 = verified
  section       findings | watch | not_for_us | commercial  (the answer standard, method §8b)
  first_observed_at, last_checked_at, refs
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

WORLDS = {
    "Sports & competition": ["sport", "sports", "football", "nfl", "fitness", "training", "gym", "competition"],
    "Gaming & digital worlds": ["gaming", "game", "games", "gamer", "gamers", "digital"],
    "Music & dance": ["music", "dance", "song", "sound", "concert"],
    "Fashion": ["fashion", "clothing", "outfit", "outfits", "style", "apparel", "dressing"],
    "Beauty": ["beauty", "skincare", "makeup", "hair", "personal care"],
    "Food": ["food", "eating", "cooking", "drink", "drinks", "recipe"],
}
SHORT = {"Sports": "Sports & competition", "Gaming": "Gaming & digital worlds", "Music": "Music & dance",
         "Fashion": "Fashion", "Beauty": "Beauty", "Food": "Food"}

# Creative Center industry lists used for the monthly top-100 rankings.
INDUSTRY_WORLD = {"14000000000": "Beauty", "22000000000": "Fashion", "25000000000": "Gaming & digital worlds",
                  "27000000000": "Food", "28000000000": "Sports & competition"}

# Relationship types (method v0.4.1). Types, not a ladder, but each one needs at
# least this much evidence, so a claim may not assert a stronger type than its
# evidence supports.
REL_STRENGTH = {
    None: 0,
    "co-occurrence": 1,
    "shared meaning": 1,
    "cross-world use observed": 2,
    "affinity": 3,
    "adoption": 3,
    "transmission": 4,
}


def _worlds(text) -> list[str]:
    if isinstance(text, list):
        text = " | ".join(text)
    text = str(text or "")
    out = [full for full in WORLDS if full in text]
    for short, full in SHORT.items():
        if re.search(rf"\b{short}\b", text) and full not in out:
            out.append(full)
    return out


def _load(name):
    return json.loads((DATA / name).read_text())


def _rel(text) -> str | None:
    """Normalise a recorded relationship label to a REL_STRENGTH key."""
    t = str(text or "").lower()
    for key in ("transmission", "adoption", "cross-world use observed", "affinity", "co-occurrence", "shared meaning"):
        if key in t:
            return key
    return None


@lru_cache(maxsize=1)
def records() -> list[dict]:
    recs: list[dict] = []

    for s in _load("dash_signals.json"):
        cal = s["outcome"] == "Calendar" or bool(CALENDAR.search(s["hashtag"]))
        recs.append(dict(
            id=f"signal:{s['hashtag']}", kind="signal", layer="calendar" if cal else "cultural",
            title=s["hashtag"],
            text=(f"{s['hashtag']}: {s['outcome']}; {s['shape']}; {s.get('posts') or 0:,} posts; "
                  f"placed under {s['theme']}" + (f" / {s['movement']}" if s.get("movement") else "")
                  + (f". Note: {s['note']}" if s.get("note") else "")),
            theme=None if s["theme"] == "UNPLACED" else s["theme"], worlds=_worlds(s["world"]),
            relationship=None if cal else "shared meaning",
            verification="calendar (seasonal, not a trend)" if cal else "placement unverified",
            level=0, outcome=s["outcome"], posts=s.get("posts") or 0,
            ages={k: s.get(k) for k in ("age_18_24", "age_25_34", "age_35_plus") if s.get(k) is not None} or None,
            section="not_for_us" if cal else ("findings" if s["outcome"] == "Supports" else "watch"),
            first_observed_at="2026-10-19", last_checked_at="2026-10-22",
            refs="snapshots/cc_hashtags_US_30d_2026-10-22.json"))

    for b in _load("dash_bridges.json"):
        rel = _rel(b["step_name"])
        recs.append(dict(
            id=f"bridge:{b['theme']}", kind="bridge", layer="cultural", title=f"{b['theme']} bridge",
            text=f"{b['theme']} links {b['worlds']}: {b['link']} Crossover evidence: {b['crossover_evidence']}",
            theme=b["theme"], worlds=_worlds(b["worlds"]), relationship=rel,
            verification=b["verification_status"],
            level=2 if rel == "adoption" else 1 if rel == "cross-world use observed" else 0, section="findings",
            commercial=b.get("commercial"), first_observed_at=b["first_observed_at"],
            last_checked_at=b["last_checked_at"], refs=b["evidence_refs"]))

    for c in _load("dash_communities.json"):
        aud = c["label"].startswith("AUDIENCE")
        if not aud:
            continue  # people are carried by conversations (dash_conversations.json) since Nov 21
        traced = str(c["status"]).startswith("Traced")
        recs.append(dict(
            id=f"community:{c['community']}", kind="community", layer="commercial" if aud else "cultural",
            title=c["community"],
            text=f"{c['community']} ({c['label']}; {c['status']}). Evidence: {c['evidence']}",
            theme=c["theme"], worlds=_worlds(c["worlds"]),
            relationship="cross-world use observed" if traced and len(_worlds(c["worlds"])) > 1 else "shared meaning",
            verification=c["verification"], level=1 if traced else 0, label=c["label"], section="commercial",
            first_observed_at=c["first_observed_at"], last_checked_at=c["last_checked_at"],
            refs="dash_communities.json"))

    for m in _load("dash_movements.json"):
        recs.append(dict(
            id=f"movement:{m['id']}", kind="movement", layer="landscape", title=f"{m['id']} {m['movement']}",
            text=f"{m['id']} {m['movement']} ({m['stage']}). {m['what']} Sources: {m['sources']}.",
            theme=m["theme"], worlds=_worlds(m["world"]), relationship=None,
            verification=m["evidence_status"], level=2 if m["evidence_status"].startswith("Meets") else 0,
            section="findings" if m["evidence_status"].startswith("Meets") else "watch",
            first_observed_at="2026-10-15", last_checked_at="2026-10-21", refs=f"movements: {m['sources']}"))

    for i, l in enumerate(_load("dash_links.json")):
        if l["layer"] != "Commercial":
            continue
        recs.append(dict(
            id=f"commercial:{i}", kind="commercial", layer="commercial", title=l["evidence"],
            text=f"Commercial layer ({l['kind']}): {l['evidence']}. {l.get('detail') or ''}".strip(),
            theme=l["theme"], worlds=l.get("worlds") or [], relationship=None,
            verification=l["verification_status"], level=0, section="commercial",
            first_observed_at=l["first_observed_at"], last_checked_at=l["last_checked_at"],
            refs=l["evidence_refs"]))

    recs.extend(_expression_records())
    recs.extend(_conversation_records())
    recs.extend(_search_records())

    recs.extend(_rank_records())
    return recs


def _as_list(v):
    return v if isinstance(v, list) else ([] if v in (None, "") else [v])


def _expression_records() -> list[dict]:
    """November Culture Read expressions: what people do, with the meaning layer."""
    out = []
    for x in _load("dash_readsignals.json"):
        basis = x.get("crossover_basis") or ""
        rel = _rel(basis) or "shared meaning"
        pending = "pending" in str(x.get("what", "")) or "pending" in str(x.get("what_source", ""))
        conf = str(x.get("confidence", ""))
        level = 2 if rel == "adoption" else 0 if (pending or conf.startswith("Low")) else 1
        out.append(dict(
            id=f"expression:{x['signal']}", kind="expression", layer="cultural", title=x["signal"],
            text=(f"{x['signal']}: {x['what']} Who: {x['who']} "
                  f"Tension ({'observed: both sides in real posts' if x['signal'] in TENSION_OBSERVED else 'read'}): {x['tension']}. "
                  f"Read: {x['means']} Stage: {x['stage']}; trajectory: {x['trajectory']}; confidence: {conf}. "
                  f"Evidence: {x['evidence']}"),
            theme=(_as_list(x.get("themes")) or [None])[0], themes=_as_list(x.get("themes")),
            worlds=_worlds(x.get("worlds")), relationship=rel,
            verification=basis or "placed by shared meaning", level=level,
            section="watch" if level == 0 else "findings",
            stage=x.get("stage"), trajectory=x.get("trajectory"), confidence=conf,
            signals=_as_list(x.get("signals")), movements=x.get("movements"),
            first_observed_at="2026-11-20", last_checked_at="2026-11-23", refs=x.get("sources")))
    return out


def _conversation_records() -> list[dict]:
    """Who carries each expression: conversations named from captions and bios (Gate 2, Nov 21)."""
    out = []
    for c in _load("dash_conversations.json"):
        status = c.get("status", "")
        counted = bool(c.get("posts"))
        verified_adoption = str(c.get("id", "")) in ("dh-work", "dh-football")
        counts = (f" {c['posts']} posts, {c['creators']} creators, {round((c.get('us_share') or 0) * 100)}% US, "
                  f"{c.get('first_seen')} to {c.get('last_seen')}." if counted else "")
        out.append(dict(
            id=f"conversation:{c['conversation']}", kind="conversation",
            layer="set aside" if status == "Set aside" else "cultural", title=c["conversation"],
            text=(f"{c['conversation']} ({status}{'; ' + c['badge'] if c.get('badge') else ''}). "
                  f"What they do: {c.get('what_they_do') or ''}{counts}"
                  + (f" Read: {c['read']}" if c.get("read") else "")
                  + (f" Tension (read): {c['tension']}." if c.get("tension") else "")
                  + (f" Own words: {c['language']}." if c.get("language") else "")
                  + (f" Note: {c['note']}" if c.get("note") else "")),
            theme=(_as_list(c.get("themes")) or [None])[0], themes=_as_list(c.get("themes")),
            worlds=_worlds(c.get("worlds")),
            home_world=(_worlds((_as_list(c.get("worlds")) or [""])[0]) or [None])[0],
            relationship="adoption" if verified_adoption else "shared meaning",
            verification=c.get("badge") or status, level=2 if verified_adoption else 1 if status == "Traced" else 0,
            section="not_for_us" if status == "Set aside" else "findings" if status == "Traced" else "watch",
            people_data=counted, expressions=_as_list(c.get("expressions")), status=status,
            first_observed_at=c.get("first_seen") or "", last_checked_at="2026-11-21", refs="dash_conversations.json"))
    return out


def _search_records() -> list[dict]:
    """Google Trends per movement (US, 5 years to Nov 15): a second read on demand, never detection."""
    mv = {m["id"]: m for m in _load("dash_movements.json")}
    out = []
    for t in _load("dash_trajectory.json"):
        if t.get("change_12m") is None:
            continue
        m = mv.get(t["id"], {})
        vague = t.get("term_status", "").startswith("under review")
        chg = t["change_12m"]
        out.append(dict(
            id=f"search:{t['id']}", kind="search", layer="landscape", title=f"\"{t['term']}\" search",
            text=(f"Search interest for \"{t['term']}\" ({t['id']} {t.get('movement', '')}): {chg:+d}% over the last "
                  f"12 months vs the 12 before" + (f"; November trajectory {t['trajectory']}" if t.get("trajectory") else "")
                  + (". Term under review: may be too vague." if vague else ".")),
            theme=t.get("theme") or m.get("theme"), worlds=_worlds(m.get("world")), relationship=None,
            verification="search term under review" if vague else "search only (demand, not culture)",
            level=0, section="watch" if vague else "findings", change=chg, fading=chg <= -20,
            first_observed_at="2026-11-20", last_checked_at="2026-11-20", refs="snapshots/gtrends_US_5y_2026-11-20.json"))
    return out


CALENDAR = re.compile(r"halloween|spooky|october|november|december|bfcm|blackfriday|cybermonday|christmas|xmas|"
                      r"thanksgiving|holiday|winter20|fall20|autumn|fallvibes|diwali|navratri|trickortreat|"
                      r"costume|pumpkin|deals|sale|savings|tiktokshop|primeday|advent|giftguide|gifts?\b|newyear|winter|nails?holiday|"
                      r"trunkortreat|homecoming|backtoschool|friendsgiving|national\w*day|firstdayof|awarenessmonth|\w+month$|fall$|fallseason", re.I)

# Method rule (Dec 4): a tension is observed only when real posts show both sides; otherwise it is a read.
TENSION_OBSERVED = {'Small-win rituals ("little treat culture")'}   # "a little sweet treat" vs "I stopped buying little treats"


def _rank_records() -> list[dict]:
    """Top-100 hashtag ranks per world list: Nov 4 vs Nov 20 (Creative Center, US, 30 days).

    First read (method §8b): three or more tags in one list whose recent curves are
    identical are one moment (a single viral story under several tags), not a trend.
    """
    old = _load("cc_hashtags_US_30d_2026-11-04.json")
    new = _load("cc_hashtags_US_30d_2026-11-20.json")
    out = []
    for ind, world in INDUSTRY_WORLD.items():
        before = {h["n"]: h["r"] for h in old.get(ind, [])}
        groups: list[tuple[list[int], list[str]]] = []
        for h in new.get(ind, []):
            try:
                tail = [int(x) for x in str(h.get("c", "")).split(",")[-12:]]
            except ValueError:
                continue
            if len(tail) < 12 or max(tail) - min(tail) < 20:
                continue  # too short or too flat to say anything
            for sig, names in groups:
                if max(abs(a - b) for a, b in zip(sig, tail)) <= 2:
                    names.append(h["n"])
                    break
            else:
                groups.append((tail, [h["n"]]))
        moment_of = {n: names for _, names in groups if len(names) >= 3 for n in names}
        for h in new.get(ind, []):
            r0 = before.get(h["n"])
            move = "new to the list" if r0 is None else (f"up {r0 - h['r']} places" if r0 > h["r"]
                                                         else f"down {h['r'] - r0} places" if r0 < h["r"] else "unchanged")
            cal = bool(CALENDAR.search(h["n"]))
            grp = moment_of.get(h["n"])
            out.append(dict(
                id=f"rank:{world}:#{h['n']}", kind="rank", layer="calendar" if cal else "ranking", title=f"#{h['n']}",
                text=(f"#{h['n']} is #{h['r']} in the {world} top 100 on Nov 20 ({move} since Nov 4; {int(h['vv']):,} views)."
                      + (f" One moment, not a trend: {len(grp)} tags move together with near-identical curves ({', '.join('#' + g for g in grp)})."
                         if grp else "")),
                theme=None, worlds=[world], relationship=None,
                verification=("calendar / retail moment" if cal else "one-off moment (near-identical curves)" if grp
                              else "ranking only: not yet placed against the map"),
                level=0, section="not_for_us" if (cal or grp) else "watch",
                rank=h["r"], prev_rank=r0, hashtag=f"#{h['n']}",
                first_observed_at="2026-11-04" if r0 else "2026-11-20", last_checked_at="2026-11-20",
                refs="snapshots/cc_hashtags_US_30d_2026-11-20.json"))
        now = {h["n"] for h in new.get(ind, [])}
        for h in old.get(ind, []):          # left the list: the fading side of the same comparison
            if h["n"] in now:
                continue
            cal = bool(CALENDAR.search(h["n"]))
            out.append(dict(
                id=f"dropped:{world}:#{h['n']}", kind="dropped", layer="calendar" if cal else "ranking",
                title=f"#{h['n']}",
                text=(f"#{h['n']} left the {world} top 100 between Nov 4 and Nov 20 (was #{h['r']})."
                      + (" Seasonal: its date passed." if cal else "")),
                theme=None, worlds=[world], relationship=None,
                verification="calendar / date passed" if cal else "dropped out of the list (one comparison)",
                level=0, section="not_for_us" if cal else "watch", prev_rank=h["r"], hashtag=f"#{h['n']}",
                first_observed_at="2026-11-04", last_checked_at="2026-11-20",
                refs="snapshots/cc_hashtags_US_30d_2026-11-04.json, 2026-11-20.json"))
    return out


def by_id() -> dict[str, dict]:
    return {r["id"]: r for r in records()}


def themes() -> list[str]:
    return [t["theme"] for t in _load("dash_themes.json") if t["theme"] != "UNPLACED"]
