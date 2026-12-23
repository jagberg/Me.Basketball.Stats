"""Core-rubric scorer, version 3 (addendum 8). Supersedes score_core.py and
score_core_v2.py, which are kept unchanged. Frozen before any inventory label exists.

This measures EVENT RECONSTRUCTION: whether the saved analysis credits the same
events as the film inventory. It does not check what a report displayed.

usage: python3 -I -B score_core_v3.py N=labels-N.json D=... S=... Q=...
       python3 -I -B score_core_v3.py            (synthetic self-check only)

Label file (one per game, with a sibling <name>.sha256):
{"game": "N",
 "presence": [{"start": 0.0, "end": 31.2, "state": "on floor"}, ...],
 "events": [{"t": 550.2,            # shots: release time. others: see addenda 2-3
             "rim": 551.0,          # shots only: closest visible rim approach, or null
             "kind": "fga",         # fga ft oreb dreb ast tov stl blk
             "value": 2, "made": true,
             "unclear": []}]}       # any of: happened who value made type

Graded shot time, declared in advance per profile: N and D saved shot times are
rim-proximity times, so reference shots are compared at "rim"; S and Q saved
times are estimated release, so reference shots are compared at "t".
"""
import hashlib, json, math, os, sys

TOL = 1.5
MAX_UNSEEN = 0.10          # a zero is believed only if unseen / (on floor + unseen) is at most this
FRAME = 0.04               # 25 Hz video
END_SLACK = {"N": FRAME, "D": FRAME, "S": 1.0, "Q": 1.0}   # S, Q manifest durations are whole seconds
STATS = ["points", "oreb", "dreb", "fg%", "ft%", "3pt%", "ast", "tov", "stl", "blk"]
KINDS = {"fga", "ft", "oreb", "dreb", "ast", "tov", "stl", "blk"}
STATES = {"on floor", "confirmed bench", "off camera", "identity unresolved"}
UNSEEN = {"off camera", "identity unresolved"}
POOLS = [("fga", "ft"), ("oreb", "dreb"), ("ast",), ("tov",), ("stl",), ("blk",)]
B = "~/Movies/GloryLeague/"
GAMES = {  # scored file, its SHA-256, video seconds, anchor for reference shots
    "N": (B + "Benchmarks/20261213T030147Z-cd15d7e6/Reports/film-64ae8a458f91/analysis.json",
          "5c0598a159c387c4f4b0ebd5fa4693d2751c32662e63160291c9ee6463016d80", 3021.08, "rim"),
    "D": (B + "Benchmarks/20261213T033521Z-efb97051/Reports/2026-12-06 Maccabi Benny's Ball v Inner City Dave's Army-7ce37ca7ebc0/analysis.json",
          "d0bfd3df3057d88e9b85ba03ac2e3ed1213224da74ec5b1860dd6f82e6ea3f94", 2775.08, "rim"),
    "S": (B + "Development/ruzzty/integrated11-08/selective.analysis.json",
          "4fc0699f6561b7fc88f869b9a31e2c050a4bb6c03f7445e5367d0befded92e9d", 3145.0, "t"),
    "Q": (B + "Development/ruzzty/integrated11-22/selective.analysis.json",
          "f83d9fbf7fd00ad00b8156219b3a3e166f75d0abd58f932f1ecf35798dbeb33e", 3323.0, "t"),
}
COUNT = {"OREB": "oreb", "DREB": "dreb", "Turnover": "tov", "TOV": "tov", "Steal": "stl",
         "STL": "stl", "Assist": "ast", "AST": "ast", "Block": "blk", "BLK": "blk"}


class Bad(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Bad(msg)


def predictions(d):
    """Credited rows only (status not Uncertain), as dicts t/kind/value/made."""
    area = {round(a["t"], 2): a.get("area") for a in
            (d.get("release_areas") or {}).get("attempts", [])}
    out = []
    for e in d["events"]:
        if e.get("status") == "Uncertain" or not e.get("type"):
            continue
        ty, t = e["type"], e["t"]
        if ty in COUNT:
            out.append({"t": t, "kind": COUNT[ty]})
        elif ty == "FG":                                   # Ruzzty
            v = area.get(round(t, 2))
            out.append({"t": t, "kind": "fga", "value": v if v in (2, 3) else None,
                        "made": e.get("made")})
        elif ty == "FT":
            out.append({"t": t, "kind": "ft", "made": e.get("made")})
        else:                                              # Maccabi "2PT made" etc.
            head, _, res = ty.partition(" ")
            if res in ("made", "missed") and head in ("2PT", "3PT", "FG", "FT"):
                out.append({"t": t, "kind": "ft" if head == "FT" else "fga",
                            "value": {"2PT": 2, "3PT": 3}.get(head),
                            "made": res == "made"})
    return out


def validate(lab, game, duration):
    need(lab.get("game") == game, f"{game}: label file says game {lab.get('game')!r}")
    pres = lab.get("presence")
    need(isinstance(pres, list) and pres, f"{game}: presence intervals missing")
    need(isinstance(lab.get("events"), list), f"{game}: events list missing")
    on_frame = lambda x: abs(x / FRAME - round(x / FRAME)) < 1e-6
    at = 0.0
    for p in pres:
        need(p.get("state") in STATES, f"{game}: bad presence state {p.get('state')!r}")
        s, e = p.get("start"), p.get("end")
        need(all(isinstance(x, (int, float)) and math.isfinite(x) for x in (s, e)),
             f"{game}: presence times must be finite numbers")
        need(on_frame(s) and on_frame(e), f"{game}: presence boundary off the frame grid at {s}")
        need(abs(s - at) < 1e-6 and e > s, f"{game}: presence gap, overlap or disorder at {s}")
        at = e
    need(abs(at - duration) <= END_SLACK.get(game, FRAME) + 1e-6,
         f"{game}: presence ends at {at}, game is {duration}")
    for e in lab["events"]:
        u = set(e.get("unclear", []))
        need(e.get("kind") in KINDS, f"{game}: bad kind {e.get('kind')!r}")
        need(u <= {"happened", "who", "value", "made", "type"}, f"{game}: bad unclear {u}")
        t = e.get("t")
        need(isinstance(t, (int, float)) and math.isfinite(t) and 0 <= t <= duration,
             f"{game}: event time {t!r} out of range")
        shot = e["kind"] in ("fga", "ft")
        if shot:
            need("rim" in e, f"{game}: shot at {t} has no rim key (use null if not visible)")
            r = e["rim"]
            need(r is None or (isinstance(r, (int, float)) and 0 <= r <= duration),
                 f"{game}: bad rim time at {t}")
            need(isinstance(e.get("made"), bool) or "made" in u, f"{game}: made missing at {t}")
        if e["kind"] == "fga":
            need(e.get("value") in (2, 3) or "value" in u, f"{game}: value missing at {t}")
        st = [p["state"] for p in pres if p["start"] <= t < p["end"]]
        need(not st or st[0] == "on floor" or "who" in u or "happened" in u,
             f"{game}: clear event at {t} lies in a '{st[0] if st else ''}' interval")


def pair(refs, preds, ok=lambda i, j: True):
    """Most pairs within TOL, then least total time gap. Both lists time-sorted.
    On a line the best pairing never crosses, so an alignment table suffices.
    Ties prefer pairing the earlier items. Returns list of (ref index, pred index)."""
    n, m = len(refs), len(preds)
    best = [[(0, 0.0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            c = max(best[i + 1][j], best[i][j + 1])
            gap = abs(refs[i] - preds[j])
            if gap <= TOL and ok(i, j):
                k, cost = best[i + 1][j + 1]
                c = max(c, (k + 1, cost - gap))
            best[i][j] = c
    out, i, j = [], 0, 0
    while i < n and j < m:
        gap = abs(refs[i] - preds[j])
        k, cost = best[i + 1][j + 1]
        if gap <= TOL and ok(i, j) and best[i][j] == (k + 1, cost - gap):
            out.append((i, j)); i += 1; j += 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return out


def score_game(lab, preds, anchor="t"):
    pres = lab["presence"]
    span = lambda states: sum(p["end"] - p["start"] for p in pres if p["state"] in states)
    state_at = lambda t: next((p["state"] for p in pres if p["start"] <= t < p["end"]), None)
    bench = [p for p in preds if state_at(p["t"]) == "confirmed bench"]   # never match: extras
    cand = sorted((p for p in preds if p not in bench), key=lambda p: p["t"])

    def no_rim(e):
        return anchor == "rim" and e["kind"] in ("fga", "ft") and e.get("rim") is None

    def when(e):                        # a shot with no visible rim time falls back to release
        return e["rim"] if anchor == "rim" and e["kind"] in ("fga", "ft") and not no_rim(e) else e["t"]

    def sure(e, *attrs):
        return not set(e.get("unclear", [])) & set(attrs)

    def firm(e):                        # gradable: seen, attributed, and timed on the graded anchor
        return sure(e, "happened", "who") and not no_rim(e)

    def fits(e, p):                     # may this unclear event excuse this credit?
        if e["kind"] in ("oreb", "dreb"):
            return p["kind"] == e["kind"] or not sure(e, "type")
        if p["kind"] != e["kind"]:
            return False
        if e["kind"] in ("fga", "ft") and sure(e, "made") and p.get("made") != e.get("made"):
            return False
        return True

    partner, no_time = {}, 0            # id(pred) -> reference event (or absent)
    for kinds in POOLS:
        ev = [e for e in lab["events"] if e["kind"] in kinds]
        no_time += sum(no_rim(e) for e in ev)
        ev = sorted(ev, key=when)
        hard = [e for e in ev if firm(e)]
        soft = [e for e in ev if not firm(e)]   # may excuse a credit, never graded
        ps = [p for p in cand if p["kind"] in kinds]
        for group in (hard, soft):      # firm events get first claim on predictions
            free = [p for p in ps if id(p) not in partner]
            ok = (lambda i, j: True) if group is hard else \
                (lambda i, j: fits(group[i], free[j]))
            for i, j in pair([when(e) for e in group], [p["t"] for p in free], ok):
                partner[id(free[j])] = group[i]
    # only now drop credits in unseen time, and only those that paired with nothing
    excluded = [p for p in cand if id(p) not in partner and state_at(p["t"]) in UNSEEN]
    live = [p for p in cand if p not in excluded]
    matched = {id(r): p for p in live for r in [partner.get(id(p))] if r is not None}
    lost = lambda r: id(r) not in matched

    def judge(kind, wanted, right, clash, relevant):
        """wanted(ref): a firm reference this stat must reproduce.
        right(ref, pred): the prediction reproduces it.
        clash(ref, pred): a credit of this stat lands on a reference whose known attributes it contradicts.
        relevant(ev): the event could count toward this stat given what is known about it."""
        refs = [e for e in lab["events"] if firm(e) and wanted(e)]
        graded = {id(e) for e in refs}
        ungraded = sum(relevant(e) and id(e) not in graded for e in lab["events"])
        missed = sum(lost(r) for r in refs)
        wrong = sum(id(r) in matched and not right(r, matched[id(r)]) for r in refs)
        mine = [p for p in live if kind(p)]
        extra = sum(id(p) not in partner for p in mine) + sum(kind(p) for p in bench)
        wrong += sum(1 for p in mine for r in [partner.get(id(p))]
                     if r is not None and id(r) not in graded and clash(r, p))
        return {"n": len(refs), "missed": missed, "wrong": wrong, "extra": extra,
                "ungraded": ungraded}

    pts = lambda x: 1 if x["kind"] == "ft" else x.get("value")
    res = {}
    for k in ("ast", "tov", "stl", "blk"):
        res[k] = judge(lambda p, k=k: p["kind"] == k, lambda e, k=k: e["kind"] == k,
                       lambda r, p: True, lambda r, p: False, lambda e, k=k: e["kind"] == k)
    for k in ("oreb", "dreb"):
        res[k] = judge(lambda p, k=k: p["kind"] == k,
                       lambda e, k=k: e["kind"] == k and sure(e, "type"),
                       lambda r, p, k=k: p["kind"] == k,
                       lambda r, p, k=k: sure(r, "type") and r["kind"] != k,   # clearly the other type
                       lambda e, k=k: e["kind"] == k or
                       (e["kind"] in ("oreb", "dreb") and not sure(e, "type")))
    for name, k in (("fg%", "fga"), ("ft%", "ft")):
        res[name] = judge(lambda p, k=k: p["kind"] == k,
                          lambda e, k=k: e["kind"] == k and sure(e, "made"),
                          lambda r, p, k=k: p["kind"] == k and p.get("made") == r["made"],
                          lambda r, p, k=k: r["kind"] != k,     # the other kind of shot
                          lambda e, k=k: e["kind"] == k)
    res["3pt%"] = judge(lambda p: p["kind"] == "fga" and p.get("value") == 3,
                        lambda e: e["kind"] == "fga" and sure(e, "made", "value") and e["value"] == 3,
                        lambda r, p: p["kind"] == "fga" and p.get("value") == 3
                        and p.get("made") == r["made"],
                        lambda r, p: r["kind"] == "ft" or (sure(r, "value") and r["value"] != 3),
                        lambda e: e["kind"] == "fga" and not (sure(e, "value") and e["value"] == 2))
    res["points"] = judge(lambda p: p["kind"] in ("fga", "ft") and p.get("made") is True,
                          lambda e: e["kind"] in ("fga", "ft") and sure(e, "made", "value")
                          and e["made"] is True,
                          lambda r, p: p["kind"] == r["kind"] and p.get("made") is True
                          and pts(p) is not None and pts(p) == pts(r),
                          lambda r, p: (sure(r, "made") and r["made"] is False) or r["kind"] != p["kind"]
                          or (sure(r, "value") and pts(p) != pts(r)),   # clear miss, other kind, other value
                          lambda e: e["kind"] in ("fga", "ft")
                          and not (sure(e, "made") and e["made"] is False))
    on, unseen = span({"on floor"}), span(UNSEEN)
    zero_ok = on > 0 and unseen <= MAX_UNSEEN * (on + unseen)
    for s in STATS:
        r = res[s]
        bad = r["missed"] + r["wrong"] + r["extra"]
        # an error is an error; otherwise any event that might count but cannot be graded
        # leaves the true count unjudged
        r["status"] = ("wrong" if bad else "unknown" if r["ungraded"] else
                       "correct" if r["n"] else "correct zero" if zero_ok else "unknown")
    res["_seen"] = {"on_floor_s": round(on, 1), "bench_s": round(span({"confirmed bench"}), 1),
                    "unseen_s": round(unseen, 1),
                    "unseen_share_of_possible_floor": round(unseen / (on + unseen), 3) if on + unseen else None,
                    "credits_in_unseen": len(excluded),
                    "credits_on_bench": len(bench), "events_without_anchor_time": no_time}
    return res


def total(per_game, games=4):
    out = {}
    for s in STATS:
        st = [r[s]["status"] for r in per_game.values()]
        frac = sum(x.startswith("correct") for x in st) / games
        if "correct" not in st:                      # only ever right by showing zero
            frac = min(frac, 0.5)
        out[s] = frac
    return out


def demo():
    P = lambda *a: [{"start": s, "end": e, "state": st} for s, e, st in a]
    floor = P((0, 1000, "on floor"))
    g = lambda ev, preds, pres=floor, anchor="t": score_game({"presence": pres, "events": ev}, preds, anchor)
    ok = lambda r, s: r[s]["status"]

    # 1 missing evidence is unknown, never a correct zero
    r = g([], [], P((0, 1000, "off camera")))
    assert all(ok(r, s) == "unknown" for s in STATS)
    assert sum(total({k: r for k in "NDSQ"}).values()) == 0
    r = g([], [])
    assert all(ok(r, s) == "correct zero" for s in STATS)
    assert sum(total({k: r for k in "NDSQ"}).values()) == 5.0       # zero cap
    # a bench credit never matches a nearby live reference
    r = g([{"t": 100.5, "kind": "tov"}], [{"t": 99.8, "kind": "tov"}],
          P((0, 100, "confirmed bench"), (100, 1000, "on floor")))
    assert r["tov"]["missed"] == 1 and r["tov"]["extra"] == 1
    # 2 pairing: greedy would strand 11.0
    assert pair([10.0, 11.0], [9.0, 10.3]) == [(0, 0), (1, 1)]
    r = g([{"t": 10.0, "kind": "tov"}, {"t": 11.0, "kind": "tov"}],
          [{"t": 9.0, "kind": "tov"}, {"t": 10.3, "kind": "tov"}])
    assert ok(r, "tov") == "correct"
    # swapped outcomes cannot both pass by crossing
    shots = [{"t": 10, "rim": None, "kind": "fga", "value": 2, "made": True},
             {"t": 10.8, "rim": None, "kind": "fga", "value": 2, "made": False}]
    r = g(shots, [{"t": 10.1, "kind": "fga", "value": 2, "made": False},
                  {"t": 10.9, "kind": "fga", "value": 2, "made": True}])
    assert ok(r, "fg%") == "wrong" and r["fg%"]["wrong"] == 2 and ok(r, "points") == "wrong"
    # 3 unclear rows excuse only what they are compatible with
    miss = [{"t": 10, "kind": "fga", "made": False, "unclear": ["value"]}]
    r = g(miss, [{"t": 10.2, "kind": "ft", "made": True}])          # made FT on a clear FG miss
    assert ok(r, "points") == "wrong" and ok(r, "ft%") == "wrong"
    two = [{"t": 10, "kind": "fga", "value": 2, "unclear": ["made"]}]
    r = g(two, [{"t": 10.2, "kind": "fga", "value": 3, "made": True}])   # three on a known two
    assert ok(r, "3pt%") == "wrong" and ok(r, "fg%") == "unknown"
    reb = [{"t": 10, "kind": "oreb", "unclear": ["type"]}]
    r = g(reb, [{"t": 10.1, "kind": "oreb"}, {"t": 10.4, "kind": "dreb"}])  # one event, one excuse
    assert r["oreb"]["extra"] + r["dreb"]["extra"] == 1
    # 4 a missing value never equals another missing value
    r = g([{"t": 10, "kind": "fga", "value": 2, "made": True}],
          [{"t": 10.1, "kind": "fga", "value": None, "made": True}])
    assert ok(r, "points") == "wrong" and ok(r, "fg%") == "correct"
    # anchor: rim-time profile compares at rim, not release
    s = [{"t": 10, "rim": 12, "kind": "fga", "value": 2, "made": True}]
    p = [{"t": 12.2, "kind": "fga", "value": 2, "made": True}]
    assert ok(g(s, p, anchor="rim"), "points") == "correct" and ok(g(s, p), "points") == "wrong"
    # a shot with no visible rim time is not graded and excuses a credit near its release
    s = [{"t": 10, "rim": None, "kind": "fga", "value": 2, "made": True}]
    r = g(s, [{"t": 10.9, "kind": "fga", "value": 2, "made": True}], anchor="rim")
    assert r["points"]["n"] == 0 and r["_seen"]["events_without_anchor_time"] == 1
    assert ok(r, "points") == "unknown" and ok(r, "fg%") == "unknown"     # a known make is never a zero
    assert ok(r, "ft%") == "correct zero" and ok(r, "tov") == "correct zero"
    r = g(s, [{"t": 10.3, "kind": "ft", "made": True}], anchor="rim")     # cannot hide a made FT
    assert ok(r, "ft%") == "wrong" and ok(r, "points") == "wrong"
    r = g(s, [{"t": 10.3, "kind": "fga", "value": 2, "made": False}], anchor="rim")  # nor a wrong outcome
    assert ok(r, "fg%") == "wrong"
    # unknown outcome or rebound type leaves the count unjudged, not zero
    assert ok(g([{"t": 5, "kind": "fga", "value": 2, "unclear": ["made"]}], []), "points") == "unknown"
    r = g([{"t": 5, "kind": "oreb", "unclear": ["type"]}], [])
    assert ok(r, "oreb") == ok(r, "dreb") == "unknown" and ok(r, "tov") == "correct zero"
    # rim time inside an unseen interval: the paired credit is kept
    r = g([{"t": 99, "rim": 100.5, "kind": "fga", "value": 2, "made": True}],
          [{"t": 100.6, "kind": "fga", "value": 2, "made": True}],
          P((0, 100, "on floor"), (100, 110, "off camera"), (110, 1000, "on floor")), "rim")
    assert ok(r, "points") == "correct" and r["_seen"]["credits_in_unseen"] == 0
    r = g([], [{"t": 105, "kind": "tov"}],
          P((0, 100, "on floor"), (100, 110, "off camera"), (110, 1000, "on floor")))
    assert ok(r, "tov") == "correct zero" and r["_seen"]["credits_in_unseen"] == 1
    # bench time does not make floor observation look better
    r = g([], [], P((0, 900, "confirmed bench"), (900, 999, "off camera"), (999, 1000, "on floor")))
    assert all(ok(r, k) == "unknown" for k in STATS)
    # validation
    for bad in ({"game": "S", "presence": floor, "events": []},
                {"game": "N", "presence": P((0, 500, "on floor")), "events": []},
                {"game": "N", "presence": floor, "events": [{"t": 5, "kind": "fga", "made": True}]},
                {"game": "N", "presence": floor, "events": [{"t": 5, "kind": "dunk"}]},
                {"game": "N", "presence": floor},
                {"game": "N", "presence": P((0, 500.01, "on floor"), (500.01, 1000, "on floor")), "events": []},
                {"game": "N", "presence": P((0, 500, "on floor"), (500.04, 1000, "on floor")), "events": []},
                {"game": "N", "presence": floor,
                 "events": [{"t": 5, "kind": "ft", "made": True}]}):          # no rim key
        try:
            validate(bad, "N", 1000)
            raise AssertionError(bad)
        except Bad:
            pass
    validate({"game": "N", "presence": floor, "events": shots}, "N", 1000)
    assert predictions({"events": [{"t": 1, "type": "3PT made", "status": "Probable"},
                                   {"t": 2, "type": "Steal", "status": "Uncertain"}]}) == \
        [{"t": 1, "kind": "fga", "value": 3, "made": True}]
    print("demo ok")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        demo()
        sys.exit()
    per = {}
    try:
        for arg in sys.argv[1:]:
            g, path = arg.split("=", 1)
            need(g in GAMES and g not in per, f"unknown or repeated game {g!r}")
            src, want, duration, anchor = GAMES[g]
            src = os.path.expanduser(src)
            need(sha(src) == want, f"{g}: scored file hash mismatch")
            need(open(path + ".sha256").read().split()[0] == sha(path), f"{g}: label hash mismatch")
            lab = json.load(open(path))
            validate(lab, g, duration)
            per[g] = score_game(lab, predictions(json.load(open(src))), anchor)
            print(g, "label", sha(path)[:12], per[g].pop("_seen"))
            for s in STATS:
                print(" ", s, per[g][s])
    except Bad as e:
        sys.exit(f"REFUSED: {e}")
    print("Event reconstruction, not displayed stats.")
    if len(per) == 4:
        t = total(per)
        for s in STATS:
            print(f"{s:7} {t[s]:.2f}")
        print(f"core    {sum(t.values()):.2f} / 10")
