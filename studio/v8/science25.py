"""Evidence ledger. Integrity checks are not a substitute for editorial review."""

import hashlib, json, math
from urllib.parse import urlsplit


def digest(data):
    doc = dict(data, science=dict(data["science"]), story=dict(data["story"]))
    doc["science"].pop("review_hash", None)
    doc["story"].pop("history", None)
    return hashlib.sha256(
        json.dumps(doc, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError("V25 " + label)


def filled(v):
    return isinstance(v, str) and bool(v.strip())


def review(data):
    rows = data["beats"]
    require(all("pendulum25" not in b for b in rows), "reserved motion")
    if "science" not in data:
        require(not any("claim" in b or "trial" in b for b in rows), "missing evidence")
        return dict(status="unreviewed")
    s = data["science"]
    require(isinstance(s, dict) and "story" in data, "missing story")
    for key in ("assumptions", "limits"):
        require(
            isinstance(s.get(key), list) and s[key] and all(map(filled, s[key])), key
        )
    sources = data["sources"]
    require(isinstance(sources, list) and sources, "sources")
    for src in sources:
        require(
            isinstance(src, dict)
            and all(filled(src.get(k)) for k in ("url", "locator", "finding")),
            "source details",
        )
        url = urlsplit(src["url"])
        require(
            url.scheme == "https" and url.hostname and "." in url.hostname, "source URL"
        )
    ledger = {}
    for i, b in enumerate(rows, 1):
        key = f"b{i:02}"
        c = b.get("claim")
        require(isinstance(c, dict), key + " claim")
        kind = c.get("kind")
        require(kind in ("hypothesis", "fact", "inference", "fiction"), key + " kind")
        refs = c.get("sources", [])
        parents = c.get("based_on", [])
        require(
            isinstance(refs, list)
            and all(type(j) is int and 0 <= j < len(sources) for j in refs),
            key + " reference",
        )
        require(
            isinstance(parents, list)
            and all(
                filled(p) and p in ledger and ledger[p]["kind"] in ("fact", "inference")
                for p in parents
            ),
            key + " premise",
        )
        if kind == "fact":
            require(refs, key + " missing source")
        if kind == "inference":
            require(parents and filled(c.get("reason")), key + " reasoning")
        if b.get("epilogue"):
            require(
                i > 1
                and all(v.get("epilogue") for v in rows[i-1:])
                and b["act"] == "conclusion"
                and rows[i - 2]["act"] == "conclusion"
                and kind == "fiction"
                and not parents
                and not refs,
                key + " invalid epilogue",
            )
            from story19 import norm

            require(
                norm(data["story"]["answer"])
                in norm(
                    " ".join(v["spoken"] for v in rows if v["act"] == "conclusion" and not v.get("epilogue"))
                ),
                key + " answer before epilogue",
            )
        elif b["act"] == "conclusion":
            require(kind in ("fact", "inference"), key + " unsupported answer")
        ledger[key] = dict(
            c,
            ancestors=sorted(
                set(parents).union(*(ledger[p]["ancestors"] for p in parents))
            ),
            evidence=sorted(set(refs).union(*(ledger[p]["evidence"] for p in parents))),
        )
    require(any(b["act"] == "conclusion" for b in rows), "missing conclusion")
    trials = [b for b in rows if "trial" in b]
    result = {}
    if trials or "experiment" in s:
        result = experiment(s.get("experiment"), trials)
        needed = {k for k, b in zip(ledger, rows) if "trial" in b}
        for k, b in zip(ledger, rows):
            if b["act"] == "conclusion":
                require(
                    ledger[k]["kind"] == "inference"
                    and needed.issubset(ledger[k]["ancestors"]),
                    k + " needs both trials",
                )
    require(
        s.get("review_hash") == digest(data),
        "script changed, revisit sources and wording",
    )
    return dict(
        status="linked", ledger=ledger, experiment=result, review_hash=s["review_hash"]
    )


def experiment(x, trials):
    require(
        isinstance(x, dict)
        and x.get("model") == "simple_pendulum"
        and len(trials) == 2,
        "experiment",
    )
    g = x.get("gravity")
    angle = x.get("degrees")
    lengths = x.get("lengths_m")
    require(
        isinstance(lengths, list)
        and len(lengths) == 2
        and all(
            type(v) in (float, int) and math.isfinite(v) and v > 0
            for v in [g, angle, *lengths]
        ),
        "SI parameters",
    )
    require(
        angle < 15 and min(lengths) / max(lengths) >= 0.25, "angle or drawing scale"
    )
    periods = [math.tau * math.sqrt(length / g) for length in lengths]
    ratio = periods[1] / periods[0]
    require(
        type(x.get("period_ratio")) in (float, int)
        and math.isclose(ratio, x["period_ratio"]),
        "period ratio",
    )
    settings = []
    for i, b in enumerate(trials):
        require(
            type(b["trial"]) is int
            and b["trial"] == i
            and b["move"] == "pendulum"
            and b["claim"]["kind"] == "inference",
            "trial order or action",
        )
        require(
            b["caption"]
            == f"{lengths[i]*100:g} cm · ≈ {periods[i]:.2f} giây".replace(".", ","),
            "trial caption",
        )
        settings.append(
            dict(
                length=144 * lengths[i] / max(lengths),
                angle=math.radians(angle),
                period=periods[i],
            )
        )
    return dict(settings=settings, ratio=ratio)
