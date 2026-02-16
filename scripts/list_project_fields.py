\
from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

from _jira import JiraClient, JiraConfig


def ensure_out_dir() -> Path:
    out_dir = Path(os.environ.get("OUTPUT_DIR", "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def stable_field_id(field_key: str) -> str:
    # Jira returns field keys like "summary" and custom field keys like "customfield_12345".
    return field_key


def main() -> None:
    load_dotenv()
    cfg = JiraConfig.from_env()
    project = os.environ.get("PROJECT_KEY", "")
    if not project:
        raise SystemExit("Missing PROJECT_KEY in .env")

    jira = JiraClient(cfg)
    out_dir = ensure_out_dir()

    # Fetch all fields via the read-only /rest/api/3/field endpoint.
    all_fields = jira.get("/rest/api/3/field")

    results: List[Dict[str, Any]] = []
    for f in all_fields:
        schema = f.get("schema") or {}
        results.append(
            {
                "fieldId": f.get("id", ""),
                "name": f.get("name", ""),
                "custom": f.get("custom", False),
                "orderable": f.get("orderable", False),
                "navigable": f.get("navigable", False),
                "searchable": f.get("searchable", False),
                "clauseNames": f.get("clauseNames") or [],
                "schema": schema,
            }
        )

    # Sort for stable output
    results.sort(key=lambda r: (str(r.get("name") or ""), str(r.get("fieldId") or "")))

    # Write JSON
    json_path = out_dir / "project_fields.json"
    json_path.write_text(json.dumps({"project": project, "fieldCount": len(results), "fields": results}, indent=2))

    # Write CSV (flatten some schema fields)
    csv_path = out_dir / "project_fields.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "fieldId",
                "name",
                "custom",
                "schema_type",
                "schema_custom",
                "schema_items",
                "schema_system",
                "clauseNames",
            ]
        )
        for r in results:
            schema = r.get("schema") or {}
            writer.writerow(
                [
                    r.get("fieldId", ""),
                    r.get("name", ""),
                    r.get("custom", False),
                    schema.get("type", ""),
                    schema.get("custom", ""),
                    schema.get("items", ""),
                    schema.get("system", ""),
                    ";".join(r.get("clauseNames") or []),
                ]
            )

    print(f"Wrote {json_path} and {csv_path} ({len(results)} fields).")


if __name__ == "__main__":
    main()
