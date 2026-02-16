\
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


@dataclass(frozen=True)
class JiraConfig:
    base_url: str
    email: str
    api_token: str

    @staticmethod
    def from_env() -> "JiraConfig":
        base_url = os.environ.get("JIRA_BASE_URL", "").rstrip("/")
        email = os.environ.get("JIRA_EMAIL", "")
        api_token = os.environ.get("JIRA_API_TOKEN", "")
        missing = [k for k, v in [("JIRA_BASE_URL", base_url), ("JIRA_EMAIL", email), ("JIRA_API_TOKEN", api_token)] if not v]
        if missing:
            raise SystemExit(f"Missing required env vars: {', '.join(missing)}")
        return JiraConfig(base_url=base_url, email=email, api_token=api_token)


class JiraClient:
    def __init__(self, cfg: JiraConfig, timeout_s: int = 60) -> None:
        self.cfg = cfg
        self.timeout_s = timeout_s
        self.session = requests.Session()
        self.session.auth = (cfg.email, cfg.api_token)
        self.session.headers.update({"Accept": "application/json"})

    def _url(self, path: str) -> str:
        if not path.startswith("/"):
            path = "/" + path
        return f"{self.cfg.base_url}{path}"

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        r = self.session.get(self._url(path), params=params, timeout=self.timeout_s)
        if r.status_code >= 400:
            # Try to include Jira error payload if present.
            try:
                payload = r.json()
            except Exception:
                payload = r.text
            raise RuntimeError(f"GET {path} failed: {r.status_code} {r.reason}\n{payload}")
        return r.json()
