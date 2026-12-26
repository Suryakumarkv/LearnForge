"""Layer D repository for the 470-company LeetCode catalog stored in compressed JSON."""

import gzip
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "company_leetcode.json.gz"


@lru_cache(maxsize=1)
def _load_catalog() -> Dict[str, Any]:
    if not DATA_FILE.exists():
        return {"problems": [], "companies": [], "by_slug": {}, "by_name": {}, "prob_by_slug": {}}

    with gzip.open(DATA_FILE, "rt", encoding="utf-8") as fh:
        raw = json.load(fh)

    problems = raw.get("problems", [])
    companies = raw.get("companies", [])
    by_slug = {c["slug"]: c for c in companies}
    by_name = {c["name"].strip().lower(): c for c in companies}
    prob_by_slug = {p["s"]: idx for idx, p in enumerate(problems)}
    return {
        "problems": problems,
        "companies": companies,
        "by_slug": by_slug,
        "by_name": by_name,
        "prob_by_slug": prob_by_slug,
    }


class CompanyLeetCodeRepository:
    """Provides indexed read access to company-wise LeetCode problem sets."""

    def get_catalog_stats(self) -> Tuple[int, int]:
        cat = _load_catalog()
        return len(cat["companies"]), len(cat["problems"])

    def list_companies(
        self, search: Optional[str] = None, limit: int = 60, offset: int = 0
    ) -> Tuple[int, List[Dict[str, Any]]]:
        companies: List[Dict[str, Any]] = _load_catalog()["companies"]
        if search and search.strip():
            q = search.strip().lower()
            filtered = [c for c in companies if q in c["name"].lower()]
        else:
            filtered = companies
        return len(filtered), filtered[offset : offset + limit]

    def get_company(self, company_slug: str) -> Optional[Dict[str, Any]]:
        cat = _load_catalog()
        return cat["by_slug"].get(company_slug.strip().lower())

    def find_company_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        cat = _load_catalog()
        return cat["by_name"].get(name.strip().lower())

    def get_problems_list(self) -> List[Dict[str, Any]]:
        return _load_catalog()["problems"]

    def get_problem_by_slug(self, problem_slug: str) -> Optional[Dict[str, Any]]:
        cat = _load_catalog()
        idx = cat["prob_by_slug"].get(problem_slug.strip().lower())
        if idx is None:
            return None
        return cat["problems"][idx]
