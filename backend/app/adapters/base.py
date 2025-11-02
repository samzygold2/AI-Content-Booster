from __future__ import annotations
from typing import Protocol
from uuid import uuid4


class PlatformAdapter(Protocol):
    def post_text(self, *, text: str, is_short_form: bool) -> str: ...
    def post_media(self, *, text: str, media_url: str, is_short_form: bool) -> str: ...


class MockAdapter:
    def __init__(self, platform: str):
        self.platform = platform

    def post_text(self, *, text: str, is_short_form: bool) -> str:
        return f"{self.platform.lower()}_text_{uuid4().hex[:8]}"

    def post_media(self, *, text: str, media_url: str, is_short_form: bool) -> str:
        return f"{self.platform.lower()}_media_{uuid4().hex[:8]}"


# Registry placeholder. Replace with real adapters as they’re implemented.
_ADAPTERS: dict[str, PlatformAdapter] = {
    "X": MockAdapter("X"),
    "Instagram": MockAdapter("Instagram"),
    "LinkedIn": MockAdapter("LinkedIn"),
    "TikTok": MockAdapter("TikTok"),
    "YouTube": MockAdapter("YouTube"),
}


def get_adapter(platform: str) -> PlatformAdapter:
    plat = (platform or '').strip()
    return _ADAPTERS.get(plat, MockAdapter(plat or "generic"))
