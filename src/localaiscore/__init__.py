"""Read your Local AI Score results: how often ChatGPT, Claude and Perplexity name a local business."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

__version__ = "0.1.0"
URL = "https://localaiscore.com/api/v1"


class LocalAIScoreError(Exception):
    """The server refused the request or could not answer it."""


class Client:
    """Read-only client. Create a key under "Connect AI" in your account, or set LOCALAISCORE_API_KEY."""

    def __init__(self, api_key: str | None = None, url: str = URL, timeout: float = 30):
        self._key, self.url, self.timeout = api_key or os.environ.get("LOCALAISCORE_API_KEY", ""), url, timeout
        if not self._key:
            raise LocalAIScoreError("No key. Pass api_key or set LOCALAISCORE_API_KEY.")

    def _get(self, path: str, **query) -> dict:
        address = self.url + path + ("?" + urllib.parse.urlencode(query) if query else "")
        request = urllib.request.Request(address, headers={"x-api-key": self._key, "User-Agent": f"localaiscore-python/{__version__}"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as ex:
            try:
                text = json.load(ex)["error"]
            except (ValueError, KeyError, TypeError):
                text = ex.reason
            raise LocalAIScoreError(f"{ex.code}: {text}") from None
        except (urllib.error.URLError, TimeoutError) as ex:
            raise LocalAIScoreError(f"No connection: {getattr(ex, 'reason', ex)}") from None
        except ValueError:
            raise LocalAIScoreError("The server sent no valid JSON.") from None

    def companies(self) -> list[dict]:
        """Companies and markets in your account, with their IDs."""
        return self._get("/companies")["companies"]

    def score(self, company_id: int) -> dict:
        """Share of AI answers that name the company, per AI, with range, change and history."""
        return self._get(f"/companies/{int(company_id)}/score")

    def ranking(self, company_id: int, limit: int = 20) -> dict:
        """All companies the AIs named, most named first."""
        return self._get(f"/companies/{int(company_id)}/ranking", limit=limit)

    def questions(self, company_id: int) -> dict:
        """How often each question led to the company."""
        return self._get(f"/companies/{int(company_id)}/questions")

    def sources(self, company_id: int, limit: int = 20) -> dict:
        """Sites cited by OpenAI and Claude."""
        return self._get(f"/companies/{int(company_id)}/sources", limit=limit)

    def tasks(self, company_id: int) -> dict:
        """Open tasks, and what changed after finished ones."""
        return self._get(f"/companies/{int(company_id)}/tasks")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="localaiscore", description="Read your Local AI Score results as JSON. The key comes from LOCALAISCORE_API_KEY.")
    parser.add_argument("what", choices=["companies", "score", "ranking", "questions", "sources", "tasks"])
    parser.add_argument("company_id", type=int, nargs="?", help="ID from 'localaiscore companies'")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    if (args.company_id is None) != (args.what == "companies"):
        parser.error("companies takes no ID, all other commands need one")
    try:
        method = getattr(Client(), args.what)
        data = method() if args.company_id is None else method(args.company_id)
    except LocalAIScoreError as ex:
        print(ex, file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2))
    return 0
