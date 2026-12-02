"""Builds demo/epg.xml (the demo playlist's TV guide) for the days around today.

The schedule is one made-up week (epg-week.json) repeated, so the guide never runs out.
Run every night by .github/workflows/demo-guide.yml. Python standard library only.
Usage: python demo/make_epg.py [days_back] [days_ahead]
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACK = int(sys.argv[1]) if len(sys.argv) > 1 else 2
AHEAD = int(sys.argv[2]) if len(sys.argv) > 2 else 21

data = json.load(open(os.path.join(HERE, "epg-week.json"), encoding="utf-8"))
today = dt.datetime.now(dt.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
first = today - dt.timedelta(days=BACK)
last = today + dt.timedelta(days=AHEAD)
monday = first - dt.timedelta(days=first.weekday())  # the template week starts on a Monday


def stamp(t):
    return t.strftime("%Y%m%d%H%M%S") + " +0000"


out = ['<?xml version="1.0" encoding="UTF-8"?>', "<tv>"]
for cid, name in data["channels"]:
    out.append(f'<channel id="{cid}"><display-name>{name}</display-name></channel>')
for cid, _ in data["channels"]:
    week = data["week"].get(cid)
    if not week:
        continue
    # Every programme start from the Monday before `first` to past `last`, in order.
    starts = []
    w = monday - dt.timedelta(days=7)
    while w < last + dt.timedelta(days=7):
        for minute, title, desc in week:
            starts.append((w + dt.timedelta(minutes=minute), title, desc))
        w += dt.timedelta(days=7)
    # Each programme runs until the next one starts, so there are no gaps or overlaps.
    for (start, title, desc), (nxt, _, _) in zip(starts, starts[1:]):
        if nxt <= first or start >= last:
            continue
        d = f"<desc>{desc}</desc>" if desc else ""
        out.append(f'<programme start="{stamp(start)}" stop="{stamp(nxt)}" channel="{cid}"><title>{title}</title>{d}</programme>')
out.append("</tv>")

with open(os.path.join(HERE, "epg.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print(f"epg.xml: {len(out) - 3} lines, {first:%d %b} to {last:%d %b %Y}")
