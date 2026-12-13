#!/usr/bin/env python3
"""2026 iMessage Wrapped — computes aggregates from chat.db and writes wrapped_2026.json.

Usage: python3 wrapped.py [--db chat.db] [--contacts PATH.abcddb ...] [--year 2026]
Only aggregates leave this script (plus the 3 haha'd lines for the top-3 "Funniest").
"""
import argparse, glob, json, os, re, sqlite3, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

APPLE_EPOCH = 978307200
HAHA_EMOJI = {"😂", "🤣"}
TAPBACK_NAMES = {2000: "❤️ Love", 2001: "👍 Like", 2002: "👎 Dislike", 2003: "😂 Haha",
                 2004: "‼️ Emphasize", 2005: "❓ Question", 2006: "Emoji", 2007: "Sticker"}
LAUGHED_RE = re.compile(r'^Laughed at [“"](.*)[”"]\s*$', re.S)

ap = argparse.ArgumentParser()
ap.add_argument("--db", default="chat.db")
ap.add_argument("--contacts", nargs="*", default=None)
ap.add_argument("--year", type=int, default=2026)
ap.add_argument("--out", default="wrapped_2026.json")
args = ap.parse_args()

# ---------------------------------------------------------------- helpers
def ts(apple_ns):
    if not apple_ns:
        return None
    v = apple_ns / 1e9 if apple_ns > 1e11 else apple_ns  # pre-2017 rows stored seconds
    return datetime.fromtimestamp(v + APPLE_EPOCH)  # local time

def to_apple_ns(dt):
    return int((dt.timestamp() - APPLE_EPOCH) * 1e9)

def decode_attributed_body(blob):
    """Extract the NSString payload from an NSAttributedString typedstream blob."""
    if not blob:
        return None
    i = blob.find(b"NSString")
    if i < 0:
        return None
    j = blob.find(b"+", i + 8)  # typedstream '+' marks the C-string that follows
    if j < 0 or j > i + 20:
        return None
    p = j + 1
    n = blob[p]
    if n == 0x81:
        length = int.from_bytes(blob[p + 1:p + 3], "little"); p += 3
    elif n == 0x82:
        length = int.from_bytes(blob[p + 1:p + 5], "little"); p += 5
    else:
        length = n; p += 1
    try:
        return blob[p:p + length].decode("utf-8", errors="replace")
    except Exception:
        return None

def body(text, ab):
    t = text if text is not None else decode_attributed_body(ab)
    return t.replace("\ufffc", "").strip() if t else t

def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d[-10:] if len(d) >= 10 else d

def norm_handle(h):
    h = (h or "").strip()
    if "@" in h:
        return h.lower()
    return norm_phone(h) or h

# emoji: base pictograph + optional skin tone / VS16, joined by ZWJ; or flag pairs
_EMO_BASE = "[\U0001F300-\U0001FAFF☀-➿⬀-⯿⌀-⏿←-⇿㊗㊙©®‼⁉™ℹ]"
EMOJI_RE = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})|"
    f"(?:{_EMO_BASE}[\U0001F3FB-\U0001F3FF️]*(?:‍{_EMO_BASE}[\U0001F3FB-\U0001F3FF️]*)*)")

def emojis(s):
    out = []
    for m in EMOJI_RE.findall(s or ""):
        e = m.replace("️", "")
        if e and e not in "©®™":
            out.append(e)
    return out

# ---------------------------------------------------------------- contacts
def load_vcf(path, by_key):
    """Contacts.app export (File › Export › Export vCard…): FN/N + TEL/EMAIL per card."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    raw = re.sub(r"\r?\n[ \t]", "", raw)  # unfold continuation lines
    for card in raw.split("BEGIN:VCARD")[1:]:
        fn = n = org = None; keys = []
        for line in card.splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            prop = k.split(";")[0].split(".")[-1].upper()  # strip "item1." group prefix
            v = v.strip().replace("\\,", ",").replace("\\;", ";")
            if prop == "FN": fn = v
            elif prop == "N":
                parts = v.split(";")
                n = " ".join(x for x in (parts[1] if len(parts) > 1 else "", parts[0]) if x)
            elif prop == "ORG": org = v.split(";")[0]
            elif prop == "TEL": keys.append(norm_phone(v))
            elif prop == "EMAIL": keys.append(v.lower())
        name = fn or n or org
        if name:
            for key in keys:
                if key:
                    by_key.setdefault(key, name)

def load_contacts(paths):
    by_key = {}
    for p in paths:
        if p.lower().endswith(".vcf"):
            load_vcf(p, by_key)
            continue
        try:
            c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            names = {}
            for pk, fn, ln, org, nick in c.execute(
                    "select Z_PK, ZFIRSTNAME, ZLASTNAME, ZORGANIZATION, ZNICKNAME from ZABCDRECORD"):
                n = " ".join(x for x in (fn, ln) if x) or nick or org
                if n:
                    names[pk] = n.strip()
            for owner, num in c.execute("select ZOWNER, ZFULLNUMBER from ZABCDPHONENUMBER"):
                if owner in names and num:
                    by_key.setdefault(norm_phone(num), names[owner])
            for owner, em in c.execute("select ZOWNER, ZADDRESS from ZABCDEMAILADDRESS"):
                if owner in names and em:
                    by_key.setdefault(em.strip().lower(), names[owner])
        except Exception as e:
            print(f"warn: contacts {p}: {e}", file=sys.stderr)
    return by_key

contact_paths = args.contacts
if contact_paths is None:  # default: a contacts.vcf export sitting next to chat.db
    contact_paths = [p for p in ("contacts.vcf",) if os.path.exists(p)]
    if not contact_paths:
        print("note: no contacts.vcf found; people will show as phone numbers", file=sys.stderr)
contacts = load_contacts(contact_paths)
print(f"contacts: {len(contacts)} phone/email keys from {len(contact_paths)} db(s)", file=sys.stderr)

# ---------------------------------------------------------------- load messages
db = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
start = datetime(args.year, 1, 1)
end = datetime(args.year + 1, 1, 1)
S, E = to_apple_ns(start), to_apple_ns(end)

handles = {}  # handle ROWID -> person key
for rid, hid in db.execute("select ROWID, id from handle"):
    handles[rid] = norm_handle(hid)

def person_name(key):
    return contacts.get(key, key)

def pid(handle_rowid):
    """Stable person id: contact name when known (merges phone+email), else normalized handle."""
    k = handles.get(handle_rowid)
    return person_name(k) if k else None

chats = {}
for rid, style, disp, ident in db.execute("select ROWID, style, display_name, chat_identifier from chat"):
    chats[rid] = {"group": style == 43, "name": disp or "", "ident": ident}
chat_members = defaultdict(set)
for cid, hid in db.execute("select chat_id, handle_id from chat_handle_join"):
    p = pid(hid)
    if p:
        chat_members[cid].add(p)

def chat_label(cid):
    c = chats[cid]
    if c["name"]:
        return c["name"]
    mem = sorted(chat_members[cid])
    firsts = [m.split(" ")[0] if not m[:1].isdigit() and "@" not in m else m for m in mem]
    return ", ".join(firsts[:3]) + (f" +{len(firsts) - 3}" if len(firsts) > 3 else "")

rows = db.execute("""
  select m.ROWID, m.guid, m.text, m.attributedBody, m.handle_id, m.is_from_me, m.date, m.date_read,
         m.associated_message_type, m.associated_message_guid, m.associated_message_emoji,
         m.item_type, cmj.chat_id
  from message m left join chat_message_join cmj on cmj.message_id = m.ROWID
  where m.date >= ? and m.date < ? order by m.date""", (S, E)).fetchall()
print(f"rows in {args.year}: {len(rows)}", file=sys.stderr)

msgs = []          # real messages
reactions = []     # tapbacks (add + remove)
android_laughs = []
seen_guid = set()
for (rid, guid, text, ab, hid, me, date, dread, atype, aguid, aemoji, itype, cid) in rows:
    if guid in seen_guid:  # a message can join >1 chat (rare); keep first
        continue
    seen_guid.add(guid)
    t = ts(date)
    if 2000 <= (atype or 0) < 4000:
        reactions.append(dict(me=me, who=pid(hid), t=t, type=atype, guid=aguid, emoji=aemoji, chat=cid))
        continue
    if (atype or 0) != 0 or itype != 0 or cid is None:
        continue  # stickers, group events, system rows
    txt = body(text, ab)
    if not me and txt and LAUGHED_RE.match(txt):
        android_laughs.append(dict(who=pid(hid), t=t, chat=cid, quoted=LAUGHED_RE.match(txt).group(1)))
        continue
    msgs.append(dict(guid=guid, me=bool(me), who=pid(hid), t=t, read=dread, chat=cid, text=txt))

msg_by_guid = {m["guid"]: m for m in msgs}
print(f"messages: {len(msgs)}  reactions: {len(reactions)}  android laughs: {len(android_laughs)}", file=sys.stderr)

def other_party(cid):
    mem = chat_members.get(cid)
    return next(iter(mem)) if mem and len(mem) == 1 else None

for m in msgs:
    if not chats[m["chat"]]["group"]:
        m["peer"] = other_party(m["chat"]) or m["who"]

# ---------------------------------------------------------------- core counts
sent = sum(m["me"] for m in msgs)
received = len(msgs) - sent
person_counts = defaultdict(lambda: [0, 0])   # 1:1 only: [sent, received]
group_counts = defaultdict(lambda: [0, 0])
for m in msgs:
    if chats[m["chat"]]["group"]:
        group_counts[m["chat"]][0 if m["me"] else 1] += 1
    elif m.get("peer"):
        person_counts[m["peer"]][0 if m["me"] else 1] += 1

top_people = sorted(person_counts.items(), key=lambda kv: -sum(kv[1]))[:10]
# merge same-named group chats split across chat rows
gmerge = defaultdict(lambda: [0, 0, 0])
for cid, (s, r) in group_counts.items():
    key = chat_label(cid)
    gmerge[key][0] += s; gmerge[key][1] += r
    gmerge[key][2] = max(gmerge[key][2], len(chat_members[cid]) + 1)
top_groups = sorted(gmerge.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:8]

by_month = [[0, 0] for _ in range(12)]
by_wd = [[0, 0] for _ in range(7)]
by_hour = [[0, 0] for _ in range(24)]
heat = [[0] * 24 for _ in range(7)]
by_day = Counter()
for m in msgs:
    k = 0 if m["me"] else 1
    by_month[m["t"].month - 1][k] += 1
    by_wd[m["t"].weekday()][k] += 1
    by_hour[m["t"].hour][k] += 1
    heat[m["t"].weekday()][m["t"].hour] += 1
    by_day[m["t"].date()] += 1
busiest_day = by_day.most_common(1)[0]

# ---------------------------------------------------------------- latest-night texter
# messages they sent me (any chat) between midnight and 4:59am
night = Counter(); total_from = Counter()
for m in msgs:
    if not m["me"] and m["who"]:
        total_from[m["who"]] += 1
        if m["t"].hour < 5:
            night[m["who"]] += 1
night_top = [{"name": p, "n": n, "share": round(100 * n / total_from[p], 1)} for p, n in night.most_common(5)]
my_night = sum(1 for m in msgs if m["me"] and m["t"].hour < 5)

# ---------------------------------------------------------------- streaks (1:1)
days_with = defaultdict(set)
for m in msgs:
    if m.get("peer"):
        days_with[m["peer"]].add(m["t"].date())
streaks = []
for p, ds in days_with.items():
    ds = sorted(ds); best = cur = 1; bstart = cstart = ds[0]; bend = ds[0]
    for a, b in zip(ds, ds[1:]):
        if b - a == timedelta(days=1):
            cur += 1
        else:
            cur = 1; cstart = b
        if cur > best:
            best, bstart, bend = cur, cstart, b
    streaks.append({"name": p, "days": best, "from": bstart.isoformat(), "to": bend.isoformat()})
streaks.sort(key=lambda x: -x["days"])

# ---------------------------------------------------------------- reply times (1:1)
# gap from the last message of one side to the first message of the other side; ignore gaps > 12h
MAXGAP = 12 * 3600
my_gaps, their_gaps = [], []
per_person_gap = defaultdict(lambda: [[], []])
by_chat = defaultdict(list)
for m in msgs:
    by_chat[m["chat"]].append(m)
for cid, ms in by_chat.items():
    if chats[cid]["group"]:
        continue
    for a, b in zip(ms, ms[1:]):
        if a["me"] != b["me"]:
            g = (b["t"] - a["t"]).total_seconds()
            if 0 <= g <= MAXGAP:
                (my_gaps if b["me"] else their_gaps).append(g)
                if b.get("peer"):
                    per_person_gap[b["peer"]][0 if b["me"] else 1].append(g)

def median(xs):
    xs = sorted(xs); n = len(xs)
    return None if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)

reply = {
    "mine_median_s": median(my_gaps), "theirs_median_s": median(their_gaps),
    "mine_mean_s": sum(my_gaps) / len(my_gaps) if my_gaps else None,
    "theirs_mean_s": sum(their_gaps) / len(their_gaps) if their_gaps else None,
    "n_mine": len(my_gaps), "n_theirs": len(their_gaps),
}
# fastest / slowest responders among top people (median, both directions)
reply_people = []
for p, _ in top_people:
    mg, tg = per_person_gap[p]
    if len(mg) >= 10 and len(tg) >= 10:
        reply_people.append({"name": p, "mine_s": median(mg), "theirs_s": median(tg)})

# ---------------------------------------------------------------- emoji
emo_me, emo_them = Counter(), Counter()
for m in msgs:
    (emo_me if m["me"] else emo_them).update(emojis(m["text"]))

# ---------------------------------------------------------------- tapbacks
def tap_label(r):
    base = r["type"] % 1000 + 2000
    if base == 2006:
        return r["emoji"] or "Emoji"
    return TAPBACK_NAMES.get(base, str(base))

tap_me, tap_them = Counter(), Counter()
for r in reactions:
    if r["type"] < 3000:
        (tap_me if r["me"] else tap_them)[tap_label(r)] += 1

# ---------------------------------------------------------------- left on read (1:1)
# an incoming message I read, that is the last incoming before my next message, and I sent nothing
# (text or tapback) in that chat within 24h — or ever.
my_activity = defaultdict(list)
for m in msgs:
    if m["me"]:
        my_activity[m["chat"]].append(m["t"])
for r in reactions:
    if r["me"] and r["chat"] is not None:
        my_activity[r["chat"]].append(r["t"])
for v in my_activity.values():
    v.sort()
import bisect
left_on_read = Counter(); incoming_runs = Counter()
for cid, ms in by_chat.items():
    if chats[cid]["group"]:
        continue
    acts = my_activity.get(cid, [])
    for i, m in enumerate(ms):
        if m["me"]:
            continue
        nxt = ms[i + 1] if i + 1 < len(ms) else None
        if nxt is not None and not nxt["me"]:
            continue  # only the end of an incoming run
        peer = m.get("peer")
        if not peer:
            continue
        incoming_runs[peer] += 1
        if not m["read"]:
            continue
        k = bisect.bisect_right(acts, m["t"])
        if k >= len(acts) or (acts[k] - m["t"]).total_seconds() > 86400:
            left_on_read[peer] += 1
lor = [{"name": p, "n": n, "rate": round(100 * n / incoming_runs[p], 1)}
       for p, n in left_on_read.most_common(8)]

# ---------------------------------------------------------------- HAHA awards
def strip_guid(g):
    if not g:
        return None
    if g.startswith("p:"):
        return g.split("/", 1)[1] if "/" in g else g
    if g.startswith("bp:"):
        return g[3:]
    return g

def is_haha(r):
    base = r["type"] % 1000
    return base == 3 or (base == 6 and r["emoji"] in HAHA_EMOJI)

# net adds minus removals per (reactor, target); clamp to {0,1}
net = Counter()
for r in reactions:
    if not is_haha(r):
        continue
    reactor = "ME" if r["me"] else r["who"]
    key = (reactor, strip_guid(r["guid"]))
    net[key] += 1 if r["type"] < 3000 else -1
haha_edges = [k for k, v in net.items() if v > 0]

# originals that predate the year: fetch from db
missing = list({g for _, g in haha_edges if g and g not in msg_by_guid})
orig = dict((g, msg_by_guid[g]) for _, g in haha_edges if g in msg_by_guid)
for i in range(0, len(missing), 500):
    chunk = missing[i:i + 500]
    q = f"select guid, is_from_me, handle_id, text, attributedBody from message where guid in ({','.join('?' * len(chunk))})"
    for g, me, hid, text, ab in db.execute(q, chunk):
        orig[g] = {"guid": g, "me": bool(me), "who": pid(hid), "text": body(text, ab)}

funny = Counter(); fans = Counter()
funny_msgs = defaultdict(list)   # person -> guids I haha'd
haha_total_on = Counter()        # guid -> total hahas from anyone
unlinked = 0
for reactor, g in haha_edges:
    o = orig.get(g)
    if not o:
        unlinked += 1
        continue
    haha_total_on[g] += 1
    if reactor == "ME":
        if not o["me"] and o["who"]:
            funny[o["who"]] += 1
            funny_msgs[o["who"]].append(g)
    elif o["me"] and reactor:
        fans[reactor] += 1

# Android "Laughed at “…”" -> credit as fan if it quotes one of my messages in that chat
android_credited = 0
for la in android_laughs:
    ms = by_chat.get(la["chat"], [])
    q = la["quoted"].strip().rstrip("…").strip()
    target = None
    for m in reversed(ms):
        if m["t"] > la["t"]:
            continue
        if m["text"] and q and (m["text"].strip() == q or m["text"].strip().startswith(q[:40])):
            target = m; break
    if target is not None:
        if target["me"] and la["who"]:
            fans[la["who"]] += 1; android_credited += 1
    elif not chats[la["chat"]]["group"] and la["who"]:
        fans[la["who"]] += 1; android_credited += 1  # 1:1 and unmatched: assume it was mine

# denominators: their messages (all chats) / my messages in chats they belong to
their_msgs = Counter(m["who"] for m in msgs if not m["me"] and m["who"])
my_msgs_by_chat = Counter(m["chat"] for m in msgs if m["me"])
my_msgs_seen = Counter()
for cid, n in my_msgs_by_chat.items():
    for p in chat_members.get(cid, ()):
        my_msgs_seen[p] += n

def award(counter, denom, k=5, min_denom=50):
    rows = []
    for p, n in counter.items():
        d = denom.get(p, 0)
        rows.append({"name": p, "n": n, "denom": d, "rate": round(100 * n / d, 2) if d else None})
    by_count = sorted(rows, key=lambda x: -x["n"])[:k]
    by_rate = sorted([r for r in rows if r["denom"] >= min_denom and r["rate"] is not None],
                     key=lambda x: -x["rate"])[:k]
    return by_count, by_rate

funny_count, funny_rate = award(funny, their_msgs)
fans_count, fans_rate = award(fans, my_msgs_seen)

def best_line(person):
    cands = [g for g in funny_msgs[person]
             if orig[g].get("text") and orig[g]["text"].replace("￼", "").strip()]
    if not cands:
        return None
    g = max(cands, key=lambda g: haha_total_on[g])
    return orig[g]["text"].replace("￼", "").strip()

for r in funny_count[:3]:
    r["line"] = best_line(r["name"])

# ---------------------------------------------------------------- output
def pair(lst):
    return [{"sent": a, "received": b} for a, b in lst]

out = {
    "year": args.year,
    "generated": datetime.now().isoformat(timespec="minutes"),
    "range_end": max(m["t"] for m in msgs).date().isoformat(),
    "contacts_loaded": bool(contacts),
    "totals": {"messages": len(msgs), "sent": sent, "received": received,
               "people": len(person_counts), "groups": len(gmerge),
               "busiest_day": [busiest_day[0].isoformat(), busiest_day[1]],
               "tapbacks_sent": sum(tap_me.values()), "tapbacks_received": sum(tap_them.values()),
               "my_night_msgs": my_night},
    "top_people": [{"name": p, "sent": s, "received": r} for p, (s, r) in top_people],
    "top_groups": [{"name": n, "sent": s, "received": r, "members": mem} for n, (s, r, mem) in top_groups],
    "by_month": pair(by_month), "by_weekday": pair(by_wd), "by_hour": pair(by_hour), "heat": heat,
    "night": night_top, "streaks": streaks[:5], "reply": reply, "reply_people": reply_people,
    "emoji_me": emo_me.most_common(10), "emoji_them": emo_them.most_common(10),
    "tap_me": tap_me.most_common(8), "tap_them": tap_them.most_common(8),
    "left_on_read": lor,
    "haha": {"funny_count": funny_count, "funny_rate": funny_rate,
             "fans_count": fans_count, "fans_rate": fans_rate,
             "edges": len(haha_edges), "unlinked": unlinked,
             "android_laughs": len(android_laughs), "android_credited": android_credited},
}
with open(args.out, "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print(f"wrote {args.out}", file=sys.stderr)

import render  # noqa: E402
render.render(args.out, args.out.replace(".json", ".html"))
