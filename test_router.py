#!/usr/bin/env python3
"""One small OptimAI Router chat-completions test.

The API key is read only from the ROUTER_API_KEY environment variable.
It is never printed, logged, or written to a file by this script.
Providers can access request content, so use a non-sensitive prompt.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid

BASE_URL = os.environ.get(
    "ROUTER_BASE_URL", "https://api-router.optimai.network/v1"
).rstrip("/")


def main() -> int:
    parser = argparse.ArgumentParser(description="Test OptimAI Router once")
    parser.add_argument(
        "prompt",
        nargs="?",
        default="Say hello in one short sentence.",
        help="Non-sensitive test prompt",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("ROUTER_MODEL", "gemma3:1b"),
        help="Exact Router model edition ID (default: gemma3:1b)",
    )
    parser.add_argument(
        "--max-credits",
        default=os.environ.get("ROUTER_MAX_CREDITS", "1.000000"),
        help="Maximum charge cap, six-decimal string (default: 1.000000)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the request settings without calling the API",
    )
    args = parser.parse_args()

    if not re.fullmatch(r"\d+\.\d{6}", args.max_credits):
        parser.error("--max-credits must look like 1.000000")

    request_id = str(uuid.uuid4())
    if args.dry_run:
        print(f"Endpoint: POST {BASE_URL}/chat/completions")
        print(f"Model: {args.model}")
        print(f"Max charge cap: {args.max_credits} credits")
        print("Dry run only: no API call, no charge.")
        return 0

    api_key = os.environ.get("ROUTER_API_KEY", "").strip()
    if not api_key:
        print(
            "Missing ROUTER_API_KEY. Create a key in OptimAI Router, "
            "enable paid access for it, then set it in your terminal "
            "environment. Do not paste the key into chat.",
            file=sys.stderr,
        )
        return 2

    body = json.dumps(
        {
            "model": args.model,
            "messages": [{"role": "user", "content": args.prompt}],
            "max_tokens": 64,
            "stream": False,
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Idempotency-Key": request_id,
            "X-Max-Charge-Credits": args.max_credits,
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1000]
        print(f"Router returned HTTP {exc.code}: {detail}", file=sys.stderr)
        print(f"Request ID: {request_id}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Could not reach OptimAI Router: {exc.reason}", file=sys.stderr)
        print(f"Request ID: {request_id}", file=sys.stderr)
        return 1

    try:
        content = payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        print("Unexpected response shape:", file=sys.stderr)
        print(json.dumps(payload, ensure_ascii=False)[:2000], file=sys.stderr)
        return 1

    print(content)
    if payload.get("usage"):
        print(f"\nUsage: {json.dumps(payload['usage'], ensure_ascii=False)}")
    print(f"Request ID: {request_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
