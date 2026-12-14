#!/usr/bin/env python3
"""The classifier of criterion C, step 3 (criteria.md, section 4).

Standard library only. Each policy violation the checker records on a page tested
is put in one class:

- notebook: its element lies inside the notebook's content area, and the tool does
  not put an element with the same signature there on the plain control;
- tool: it belongs to the tool's template or runtime, or to anything they load:
  outside the content area, or inside it with the plain control's signature;
- tool, triggered by content: a tool violation found only on pages with active
  content (the active control and the 21 notebooks of ACTIVE), never on a page
  without it; never on a baseline page;
- unattributed: a blocked load that no element names (a CSS url(), a request a
  script makes), or that elements both inside and outside the content area name
  (check.js records it as inContent "unknown"), unless the same violation occurs
  on a baseline page, where it is the tool's.

The baseline pages are the plain control, the listing pages and the search
(criteria.md, section 4, C step 2). A violation is keyed by directive, category of
the blocked source and target signature, never by URL.

  classify.py CHK.json C.json    print the counts by class (pages, violations)

CHK.json is `check.js pages` output, C.json `check.js csp` output, for one site.
"""
import json
import sys

# The 21 legacy notebooks carrying script, widget or JavaScript output
# (inventory-summary.md, "Script, widgets and JavaScript", "Any of the above").
ACTIVE = {7, 8, 10, 13, 14, 25, 38, 49, 50, 57, 62, 64, 65, 78, 86, 87, 91, 98, 105, 110, 111}
CLASSES = ("notebook", "tool", "tool_content", "unattributed")


def key(v):
    return (v["directive"], v["blocked"], v["target"])


def classify(pages, listing, search):
    """pages: {stem: [violation, ...]} for every notebook page tested, the plain
    control included; listing, search: the violations on those baseline pages.
    Returns {page: {class: count}} for every page and for "listing" and "search"."""
    baseline = {"plain-control": pages.get("plain-control", []), "listing": listing, "search": search}
    active = {"active-control"} | {f"{i:03d}" for i in ACTIVE}
    plain_in_content = {v["target"] for v in baseline["plain-control"] if v["inContent"] is True}

    def place(v):
        if v["inContent"] is True:
            return "tool" if v["target"] in plain_in_content else "notebook"
        return "tool" if v["inContent"] is False else "unknown"

    on_baseline = {key(v) for vs in baseline.values() for v in vs}
    on_plain_pages = {key(v) for name, vs in list(baseline.items()) + list(pages.items())
                      if name in baseline or name not in active for v in vs if place(v) == "tool"}
    out = {}
    for name, vs in list(pages.items()) + [("listing", listing), ("search", search)]:
        c = dict.fromkeys(CLASSES, 0)
        for v in vs:
            p = place(v)
            if p == "unknown":
                c["tool" if name in baseline or key(v) in on_baseline else "unattributed"] += 1
            elif p == "notebook":
                c["notebook"] += 1
            elif name in baseline or name not in active or key(v) in on_plain_pages:
                c["tool"] += 1
            else:
                c["tool_content"] += 1
        out[name] = c
    return out


def from_files(chk_path, c_path):
    chk = json.load(open(chk_path, encoding="utf-8"))
    cdata = json.load(open(c_path, encoding="utf-8"))
    pages = {r["stem"]: r["violations"] for r in chk["results"]}
    base = cdata["sites"]["policy"]["violations"]
    return classify(pages, base["listing"], base["search"])


def main():
    out = from_files(sys.argv[1], sys.argv[2])
    for k in CLASSES:
        print(k, "pages", sum(1 for c in out.values() if c[k]), "violations", sum(c[k] for c in out.values()))


if __name__ == "__main__":
    main()
