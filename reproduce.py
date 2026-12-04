#!/usr/bin/env python3
"""Recreate the August 2026 Coverage Map subject comparison from its public archive."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zipfile import ZipFile

SHA = "601e5fa0433335efb765720da5e464b3588f721bc4b370a150d6512d0d8673f5"
SUBJECTS = ("english", "science", "maths")
FIELDS = ("year", "subject", "topics", "meanStrictVerifiedFree", "pctStrictGapThin",
          "meanDisplayFreeNoAccount", "pctDisplayGapThin")
ONE = Decimal("0.1")


def percentage(count, total):
    return (Decimal(100) * count / total).quantize(ONE, rounding=ROUND_HALF_UP)


def count_for(displayed, topics):
    matches = [n for n in range(topics + 1) if percentage(n, topics) == Decimal(displayed)]
    if len(matches) != 1:
        raise ValueError("Cannot uniquely recover cell count from the rounded rate")
    return matches[0]


def read_archive(archive, edition):
    if archive.stat().st_size != 4803 or hashlib.sha256(archive.read_bytes()).hexdigest() != SHA:
        raise ValueError("This is not the pinned Zenodo version 1.0.0 archive")
    with ZipFile(archive) as z:
        raw = z.read(f"{edition}/by-year-subject.csv").decode("utf-8")
        metrics = json.loads(z.read(f"{edition}/metric-definitions.json"))
    if (metrics["strictMetric"]["field"], metrics["uiVisibleMetric"]["field"]) != (
        "strictVerifiedFree", "displayFreeNoAccount"
    ):
        raise ValueError("Unexpected metric definitions")
    reader = csv.DictReader(io.StringIO(raw))
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("Unexpected CSV header")
    aggregate, cells = {s: Counter() for s in SUBJECTS}, {}
    for row in reader:
        key = row["year"], row["subject"]
        if key in cells:
            raise ValueError(f"Duplicate cell: {key}")
        n = int(row["topics"])
        strict = count_for(row["pctStrictGapThin"], n)
        display = count_for(row["pctDisplayGapThin"], n)
        cells[key] = n, strict, display
        aggregate[key[1]].update(topics=n, strict=strict, display=display)
    if set(cells) != {(f"year{n}", s) for n in range(1, 11) for s in SUBJECTS}:
        raise ValueError("Expected exactly 30 year and subject cells")
    return aggregate, cells


def chart(aggregate, edition):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 540" role="img" aria-labelledby="title desc">',
             '<title id="title">Where was free-resource coverage thinnest?</title>',
             '<desc id="desc">Share of topics with three or fewer qualifying listings under two measures.</desc>',
             '<rect width="1000" height="540" fill="white"/>',
             '<g font-family="system-ui, sans-serif" fill="#0f2942">',
             '<text x="40" y="58" font-size="37" font-weight="700">Where was free-resource coverage thinnest?</text>',
             f'<text x="40" y="92" font-size="20">England, Years 1 to 10 · Edition {edition} · Three or fewer qualifying listings</text>']
    for i, (label, colour) in enumerate((("Strict audit", "#0f2942"), ("Free, no-account card labels", "#b45309"))):
        x = 40 + i * 230
        parts.extend([f'<rect x="{x}" y="119" width="18" height="18" fill="{colour}"/>',
                      f'<text x="{x+28}" y="135" font-size="19">{label}</text>'])
    for tick in range(0, 51, 10):
        x = 190 + tick * 13
        parts.extend([f'<line x1="{x}" y1="171" x2="{x}" y2="429" stroke="#d1d5db"/>',
                      f'<text x="{x}" y="457" text-anchor="middle" font-size="16">{tick}%</text>'])
    for i, s in enumerate(SUBJECTS):
        y = 181 + i * 85
        a = aggregate[s]
        parts.append(f'<text x="40" y="{y+28}" font-size="23" font-weight="700">{s.title()}</text>')
        for j, (field, colour) in enumerate((("strict", "#0f2942"), ("display", "#b45309"))):
            r = percentage(a[field], a["topics"])
            top = y + j * 29
            width = r * 13
            parts.extend([f'<rect x="190" y="{top}" width="{width}" height="24" fill="{colour}"/>',
                          f'<text x="{202+width}" y="{top+19}" font-size="18" font-weight="700">{r}%</text>'])
    parts.extend(['<text x="40" y="493" font-size="17">Card labels are not strict verification. These figures describe the catalogue, not the wider web or paywalls.</text>',
                  '<text x="40" y="522" font-size="17">Source: TheLearnDen Research Lab · DOI: 10.5281/zenodo.24801199 · Dataset: CC BY 4.0</text>',
                  '</g></svg>'])
    return "\n".join(parts) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path, help="Original ZIP downloaded from the Zenodo record")
    p.add_argument("--edition", choices=("2026-08-24", "2026-08-30"), default="2026-08-30")
    p.add_argument("--out", type=Path, default=Path("output"))
    args = p.parse_args()
    try:
        data, cells = read_archive(args.archive, args.edition)
    except (OSError, ValueError) as e:
        p.error(str(e))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "coverage.svg").write_text(chart(data, args.edition), encoding="utf-8")
    with (args.out / "subject-summary.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(("subject", "topics", "strict_count", "strict_pct", "display_count", "display_pct"))
        for s, a in data.items():
            w.writerow((s, a["topics"], a["strict"], percentage(a["strict"], a["topics"]),
                        a["display"], percentage(a["display"], a["topics"])))
    n, strict, display = cells["year6", "english"]
    print(f"Year 6 English: {strict}/{n} strict ({percentage(strict, n)}%); "
          f"{display}/{n} card labels ({percentage(display, n)}%).")


if __name__ == "__main__":
    main()
