#!/usr/bin/env python3
"""Patch Streamlit's static index.html with crawlable SEO tags and noscript intro.

Streamlit serves site-packages/streamlit/static/index.html before any app JS runs.
Crawlers that do not execute JavaScript only see that file, so title/meta/og and a
noscript body block must live there. Idempotent: safe to re-run on an already
patched file.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TITLE = "BlastGuard AI — Kubernetes Security Remediation by Andrey Lesnikov"
DESCRIPTION = (
    "Autonomous Kubernetes security remediation: deterministic checks find the risk, "
    "NVIDIA Nemotron proposes the fix, independent verifiers decide whether it ships."
)
CANONICAL = "https://blastguard.justrunme.com/"
OG_IMAGE = "https://blastguard.justrunme.com/og.png"

SEO_HEAD = f"""    <title>{TITLE}</title>
    <meta name="description" content="{DESCRIPTION}" />
    <link rel="canonical" href="{CANONICAL}" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{TITLE}" />
    <meta property="og:description" content="{DESCRIPTION}" />
    <meta property="og:url" content="{CANONICAL}" />
    <meta property="og:image" content="{OG_IMAGE}" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{TITLE}" />
    <meta name="twitter:description" content="{DESCRIPTION}" />
    <meta name="twitter:image" content="{OG_IMAGE}" />
"""

NOSCRIPT = f"""    <noscript>
      <h1>BlastGuard AI</h1>
      <p>{DESCRIPTION} Built by Andrey Lesnikov for the Nebius x NVIDIA hackathon; open source.</p>
      <p><a href="https://devpost.com/software/blastguard-ai-ai-that-can-refuse-with-proof">Devpost</a> &middot;
      <a href="https://justrunme.com/cases/blastguard/">Case study</a> &middot;
      <a href="https://github.com/justrunme/blastguard-ai">GitHub</a></p>
      <p>The interactive demo needs JavaScript.</p>
    </noscript>
"""


def default_index() -> Path:
    import streamlit

    return Path(streamlit.__file__).resolve().parent / "static" / "index.html"


def patch(html: str) -> str:
    # Drop a previous SEO block (title through twitter:image) so re-runs stay clean.
    html = re.sub(
        r"[ \t]*<title>.*?</title>\s*"
        r"(?:[ \t]*<meta name=\"description\"[^>]*>\s*)?"
        r"(?:[ \t]*<link rel=\"canonical\"[^>]*>\s*)?"
        r"(?:[ \t]*<meta property=\"og:[^\"]+\"[^>]*>\s*)*"
        r"(?:[ \t]*<meta name=\"twitter:[^\"]+\"[^>]*>\s*)*",
        SEO_HEAD,
        html,
        count=1,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"[ \t]*<noscript>.*?</noscript>\s*",
        NOSCRIPT,
        html,
        count=1,
        flags=re.DOTALL,
    )
    if TITLE not in html:
        raise RuntimeError("SEO title was not injected; index.html structure unexpected")
    if "devpost.com/software/blastguard-ai" not in html:
        raise RuntimeError("noscript intro was not injected; index.html structure unexpected")
    return html


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "index_html",
        nargs="?",
        type=Path,
        help="Path to Streamlit static/index.html (default: installed streamlit package)",
    )
    args = parser.parse_args(argv)
    path = args.index_html or default_index()
    if not path.is_file():
        print(f"index.html not found: {path}", file=sys.stderr)
        return 1
    original = path.read_text(encoding="utf-8")
    updated = patch(original)
    if updated == original:
        print(f"already up to date: {path}")
        return 0
    path.write_text(updated, encoding="utf-8")
    print(f"patched: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
