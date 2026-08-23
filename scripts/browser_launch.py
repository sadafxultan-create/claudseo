#!/usr/bin/env python3
"""Chromium launch helper with a fallback to a pre-installed binary.

Some sandboxed environments block Playwright's own browser download
(``playwright install chromium``) but ship a Chromium binary at a fixed
path instead. Try Playwright's managed browser first and only fall back
to that path if the managed one isn't installed.
"""

from __future__ import annotations

import os

_FALLBACK_CHROMIUM_PATHS = (
    os.environ.get("CLAUDE_SEO_CHROMIUM_EXECUTABLE", ""),
    "/opt/pw-browsers/chromium",
)


def _proxy_config():
    server = (
        os.environ.get("HTTPS_PROXY")
        or os.environ.get("https_proxy")
        or os.environ.get("HTTP_PROXY")
        or os.environ.get("http_proxy")
    )
    if not server:
        return None
    config = {"server": server}
    bypass = os.environ.get("NO_PROXY") or os.environ.get("no_proxy")
    if bypass:
        config["bypass"] = bypass
    return config


def launch_chromium(p, headless: bool = True):
    proxy = _proxy_config()
    try:
        return p.chromium.launch(headless=headless, proxy=proxy)
    except Exception:
        for path in _FALLBACK_CHROMIUM_PATHS:
            if path and os.path.exists(path):
                return p.chromium.launch(
                    headless=headless, executable_path=path, proxy=proxy
                )
        raise
