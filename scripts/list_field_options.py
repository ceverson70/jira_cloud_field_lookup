\
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from _jira import JiraClient, JiraConfig


def main() -> None:
    load_dotenv()
    cfg = JiraConfig.from_env()
    jira = JiraClient(cfg)

    p = argparse.ArgumentParser(description="List select-list options for a custom field context (Jira Cloud).")
    p.add_argument("--field-id", required=True, help="Field id, e.g. customfield_12345")
    p.add_argument("--context-id", required=True, help="Context id, e.g. 67890")
    p.add_argument("--start-at", type=int, default=0)
    p.add_argument("--max-results", type=int, default=1000)
    args = p.parse_args()

    out_dir = Path(os.environ.get("OUTPUT_DIR", "out"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # Jira Cloud: options-by-context endpoint (REST API v2):
    #   GET /rest/api/2/field/{fieldId}/context/{contextId}/option
    options = jira.get(
        f"/rest/api/2/field/{args.field_id}/context/{args.context_id}/option",
        params={"startAt": args.start_at, "maxResults": args.max_results},
    )

    out_path = out_dir / f"field_{args.field_id}_context_{args.context_id}_options.json"
    out_path.write_text(json.dumps(options, indent=2))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
