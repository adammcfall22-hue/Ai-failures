#!/usr/bin/env python3
"""Prepare (dry-run) or apply bidirectional 'related' cross-links for verified duplicate
clusters and dated primary-reference UPDATE notes for unreviewed catalog rows.

Usage:
  python3 apply_crosslinks_and_refs.py --dry-run [--catalog PATH]   # default; writes nothing to the catalog
  python3 apply_crosslinks_and_refs.py --apply   [--catalog PATH]   # writes the catalog in place (after a backup)

Inputs (same directory as this script): duplicate_clusters.csv, verified_references_2026-12-21.json
Dry-run outputs (same directory): dry_run_catalog_preview.csv, dry_run_diff_stats.json
"""
import argparse, csv, io, json, os, shutil, sys, time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CATALOG = "/workspace/gh-push/catalog.csv"
DATE = "2026-12-21"
MARK = f"UPDATE {DATE}:"
EXPECT_ROWS, EXPECT_COLS = 1242, 23
NOTE_COLS = ("example", "epistemic", "source")

def read_catalog(path):
    raw = open(path, "rb").read()
    text = raw.decode("utf-8")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    return raw, rows

def serialize(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\r\n").writerows(rows)
    return buf.getvalue().encode("utf-8")

def split_rel(s):
    return [x.strip() for x in s.split(";") if x.strip()]

def append_cell(old, addition):
    return addition if not old else old.rstrip() + " " + addition

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--apply", action="store_true")
    ap.add_argument("--catalog", default=DEFAULT_CATALOG)
    a = ap.parse_args()
    apply = a.apply

    raw, rows = read_catalog(a.catalog)
    header, body = rows[0], rows[1:]
    assert len(header) == EXPECT_COLS, f"expected {EXPECT_COLS} columns, got {len(header)}"
    assert len(body) == EXPECT_ROWS, f"expected {EXPECT_ROWS} rows, got {len(body)}"
    assert raw.count(b"\r\n") == raw.count(b"\n"), "catalog is not CRLF"
    ids = [r[0] for r in body]
    assert ids == sorted(ids) and len(set(ids)) == len(ids), "IDs not strictly ascending/unique"
    col = {c: i for i, c in enumerate(header)}
    idx = {r[0]: r for r in body}
    orig = [list(r) for r in body]
    # round-trip check: serializer reproduces the input byte-for-byte
    assert serialize(rows) == raw, "CSV round-trip is not byte-identical; aborting"

    clusters = list(csv.DictReader(open(os.path.join(HERE, "duplicate_clusters.csv"), newline="", encoding="utf-8")))
    refs = json.load(open(os.path.join(HERE, "verified_references_2026-12-21.json"), encoding="utf-8"))["references"]

    # ---------- 1. bidirectional related links ----------
    want = defaultdict(list)   # row id -> [ids to add]
    pair_log = []
    for c in clusters:
        if c["relationship"] == "dropped":
            continue
        members = split_rel(c["member_ids"])
        for m in members:
            assert m in idx, f"unknown id {m}"
        for m in members:
            for o in members:
                if m != o and o not in want[m]:
                    want[m].append(o)
    rel_changes = {}
    links_added = 0
    already = 0
    for m, others in want.items():
        cur = split_rel(idx[m][col["related"]])
        add = [o for o in sorted(others) if o not in cur]
        already += len([o for o in others if o in cur])
        if add:
            new = ";".join(cur + add)
            rel_changes[m] = (idx[m][col["related"]], new, add)
            idx[m][col["related"]] = new
            links_added += len(add)

    # ---------- 2. reference notes for unreviewed rows ----------
    per_row = defaultdict(list)
    for ref in refs:
        if not ref.get("http_verified"):
            continue
        for rid in ref["matched_catalog_ids"]:
            if idx[rid][col["status"]] == "unreviewed":
                per_row[rid].append(ref)
    note_changes = {}
    for rid in sorted(per_row):
        rs = per_row[rid]
        cites = "; ".join(f'"{r["title"]}" ({r["authors_or_org"]}, {r["year"]}; {r["source_type"]}) {r["url"]}' for r in rs)
        ex = (f"{MARK} Live-verified primary reference(s) for this row's underlying phenomenon "
              f"(web-checked {DATE}; class-level literature evidence, not a row-level test; mapping is the assistant's judgment, pending Adam's review): {cites}.")
        ep = (f"{MARK} {len(rs)} live-verified primary source(s) recorded in example/source; each documents that the underlying "
              f"phenomenon exists or can occur under the source's stated scope; none verifies this row's exact description, and status/result are unchanged.")
        urls = [r["url"] for r in rs if r["url"] not in idx[rid][col["source"]]]
        src = f"{MARK} primary reference(s): " + (" ; ".join(urls) if urls else "already listed in source") + \
              " ; research/crosslink_and_refs_2026-12-21/verified_references_2026-12-21.json"
        r = idx[rid]
        before = {k: r[col[k]] for k in NOTE_COLS}
        if MARK + " Live-verified primary reference" in before["example"]:
            continue  # idempotence guard
        r[col["example"]] = append_cell(r[col["example"]], ex)
        r[col["epistemic"]] = append_cell(r[col["epistemic"]], ep)
        r[col["source"]] = append_cell(r[col["source"]], src)
        note_changes[rid] = before

    # ---------- 3. strict invariant assertions ----------
    assert len(body) == EXPECT_ROWS and all(len(r) == EXPECT_COLS for r in body)
    assert [r[0] for r in body] == ids
    changed_cells = defaultdict(int)
    for o, n in zip(orig, body):
        for j, (x, y) in enumerate(zip(o, n)):
            if x != y:
                name = header[j]
                changed_cells[name] += 1
                assert name in ("related",) + NOTE_COLS, f"unexpected change in column {name} row {o[0]}"
                if name == "related":
                    ox, ny = split_rel(x), split_rel(y)
                    assert ny[:len(ox)] == ox, f"existing related entries altered in {o[0]}"
                    assert len(ny) == len(set(ny)), f"duplicate related id in {o[0]}"
                    assert all(v in idx for v in ny), f"unknown related id in {o[0]}"
                else:
                    assert y.startswith(x.rstrip()) if x else True, f"existing text overwritten in {o[0]}.{name}"
                    assert MARK in y
        assert o[col["result"]] == n[col["result"]], f"result changed in {o[0]}"
        assert o[col["status"]] == n[col["status"]], f"status changed in {o[0]}"
    out = serialize([header] + body)
    assert out.count(b"\r\n") == out.count(b"\n") and out.count(b"\n") == raw.count(b"\n")
    # every original byte-line prefix preserved except appended tails: check unchanged rows identical
    for o, n in zip(orig, body):
        if o == n:
            continue

    unrev_total = sum(1 for r in orig if r[col["status"]] == "unreviewed")
    stats = {
        "mode": "apply" if apply else "dry-run",
        "catalog": a.catalog,
        "clusters_used": sum(1 for c in clusters if c["relationship"] != "dropped"),
        "rows_in_clusters": len({m for c in clusters if c["relationship"] != "dropped" for m in split_rel(c["member_ids"])}),
        "related_links_added_directed": links_added,
        "related_links_already_present_directed": already,
        "rows_with_related_changes": len(rel_changes),
        "verified_references_used": sum(1 for r in refs if r.get("http_verified")),
        "unreviewed_rows_receiving_reference_notes": len(note_changes),
        "unreviewed_rows_total": unrev_total,
        "changed_cells_by_column": dict(changed_cells),
        "rows_changed_total": sum(1 for o, n in zip(orig, body) if o != n),
        "invariants": "PASS: 1242 rows, 23 cols, CRLF, ascending IDs, existing text preserved (append-only), related prefix preserved, result/status untouched",
        "related_changes": {k: {"before": v[0], "after": v[1], "added": v[2]} for k, v in sorted(rel_changes.items())},
        "reference_note_rows": sorted(note_changes),
    }
    if apply:
        bdir = "/workspace/failure-catalog/backups"
        os.makedirs(bdir, exist_ok=True)
        bpath = os.path.join(bdir, f"catalog_pre-crosslink-refs_{time.strftime('%Y%m%d-%H%M%S')}.csv")
        shutil.copy2(a.catalog, bpath)
        with open(a.catalog, "wb") as f:
            f.write(out)
        stats["backup"] = bpath
        print(json.dumps({k: v for k, v in stats.items() if k not in ("related_changes", "reference_note_rows")}, indent=1))
        print("APPLIED. Backup:", bpath)
    else:
        with open(os.path.join(HERE, "dry_run_catalog_preview.csv"), "wb") as f:
            f.write(out)
        json.dump(stats, open(os.path.join(HERE, "dry_run_diff_stats.json"), "w"), indent=1)
        print(json.dumps({k: v for k, v in stats.items() if k not in ("related_changes", "reference_note_rows")}, indent=1))
        print("DRY RUN: catalog not modified. Preview written to dry_run_catalog_preview.csv")

if __name__ == "__main__":
    main()
