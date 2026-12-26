"""Build a compact, gzipped JSON index of company-wise LeetCode problems from a zip archive.

Usage:
    python -m app.scripts.build_company_leetcode_dataset <path_to_zip>
"""

import csv
import gzip
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List

TIMEFRAME_BITS = {
    "1. Thirty Days.csv": 1,
    "2. Three Months.csv": 2,
    "3. Six Months.csv": 4,
    "4. More Than Six Months.csv": 8,
}

DIFFICULTY_MAP = {
    "EASY": "Easy",
    "MEDIUM": "Medium",
    "HARD": "Hard",
}


def slugify_company(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "company"


def extract_problem_slug(url: str, title: str) -> str:
    m = re.search(r"leetcode\.com/problems/([^/?#]+)", url or "")
    if m:
        return m.group(1).strip().lower()
    return re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-")


def build_dataset(zip_path: Path, output_path: Path) -> Dict[str, Any]:
    problems_by_slug: Dict[str, int] = {}
    problems_catalog: List[Dict[str, Any]] = []
    companies_map: Dict[str, Dict[str, Any]] = {}

    with zipfile.ZipFile(zip_path, "r") as zf:
        entries = [n for n in zf.namelist() if n.endswith(".csv")]
        for entry in sorted(entries):
            parts = entry.split("/")
            if len(parts) < 3:
                continue
            company_name = parts[-2].strip()
            csv_name = parts[-1].strip()
            if not company_name:
                continue

            comp_key = company_name
            if comp_key not in companies_map:
                companies_map[comp_key] = {
                    "name": company_name,
                    "slug": slugify_company(company_name),
                    "entries": {},
                }
            comp_data = companies_map[comp_key]

            raw_text = zf.read(entry).decode("utf-8", errors="ignore")
            reader = csv.DictReader(io.StringIO(raw_text))
            tf_bit = TIMEFRAME_BITS.get(csv_name, 0)

            for row in reader:
                title = (row.get("Title") or "").strip()
                link = (row.get("Link") or "").strip().rstrip("/")
                if not title or not link:
                    continue

                diff_raw = (row.get("Difficulty") or "MEDIUM").strip().upper()
                difficulty = DIFFICULTY_MAP.get(diff_raw, "Medium")
                topics = [t.strip() for t in (row.get("Topics") or "").split(",") if t.strip()]
                p_slug = extract_problem_slug(link, title)

                if p_slug not in problems_by_slug:
                    problems_by_slug[p_slug] = len(problems_catalog)
                    problems_catalog.append(
                        {
                            "s": p_slug,
                            "t": title,
                            "u": link,
                            "d": difficulty,
                            "tp": topics,
                        }
                    )
                else:
                    # Enrich topics if first CSV seen lacked Topics column.
                    if topics and not problems_catalog[problems_by_slug[p_slug]]["tp"]:
                        problems_catalog[problems_by_slug[p_slug]]["tp"] = topics

                p_idx = problems_by_slug[p_slug]
                try:
                    freq = round(float(row.get("Frequency") or 0.0), 1)
                except ValueError:
                    freq = 0.0
                try:
                    raw_rate = float(row.get("Acceptance Rate") or 0.0)
                    acc_pct = round(raw_rate * 10000.0 if raw_rate < 0.02 else raw_rate * 100.0, 1)
                except ValueError:
                    acc_pct = 0.0

                existing = comp_data["entries"].get(p_idx)
                if existing is None:
                    comp_data["entries"][p_idx] = {
                        "i": p_idx,
                        "f": freq,
                        "a": acc_pct,
                        "tf": tf_bit,
                    }
                else:
                    existing["f"] = max(existing["f"], freq)
                    if acc_pct > 0:
                        existing["a"] = acc_pct
                    existing["tf"] |= tf_bit

    # Deduplicate company slugs just in case two names slugify identically.
    used_slugs: set[str] = set()
    companies_list: List[Dict[str, Any]] = []
    for comp in companies_map.values():
        base_slug = comp["slug"]
        slug = base_slug
        n = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{n}"
            n += 1
        used_slugs.add(slug)

        items = sorted(
            comp["entries"].values(),
            key=lambda x: (-x["f"], problems_catalog[x["i"]]["t"]),
        )
        easy = medium = hard = 0
        c30 = c3m = c6m = cgt6 = 0
        for it in items:
            d = problems_catalog[it["i"]]["d"]
            if d == "Easy":
                easy += 1
            elif d == "Medium":
                medium += 1
            else:
                hard += 1
            tf = it["tf"]
            if tf & 1:
                c30 += 1
            if tf & 2:
                c3m += 1
            if tf & 4:
                c6m += 1
            if tf & 8:
                cgt6 += 1

        companies_list.append(
            {
                "slug": slug,
                "name": comp["name"],
                "total": len(items),
                "easy": easy,
                "medium": medium,
                "hard": hard,
                "c30d": c30,
                "c3m": c3m,
                "c6m": c6m,
                "cgt6m": cgt6,
                "items": [[it["i"], it["f"], it["a"], it["tf"]] for it in items],
            }
        )

    companies_list.sort(key=lambda c: (-c["total"], c["name"]))
    payload = {
        "problems": problems_catalog,
        "companies": companies_list,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(output_path, "wt", encoding="utf-8", compresslevel=9) as fh:
        json.dump(payload, fh, separators=(",", ":"))
    return {
        "companies": len(companies_list),
        "unique_problems": len(problems_catalog),
        "bytes_gzipped": output_path.stat().st_size,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Provide zip path argument.")
    src = Path(sys.argv[1])
    dest = Path(__file__).resolve().parent.parent / "data" / "company_leetcode.json.gz"
    stats = build_dataset(src, dest)
    print(json.dumps(stats, indent=2))
