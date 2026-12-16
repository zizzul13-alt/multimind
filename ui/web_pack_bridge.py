"""Optional public bridge for private Design-DNA web theme packs.

Public MultiMind hosts call this boundary; when multimind-design-dna is absent,
it returns a boring neutral safe fallback without breaking host availability.
"""
from __future__ import annotations

from importlib import import_module
from typing import Optional


def _load_packs():
    try:
        return import_module("design_dna.web_packs")
    except Exception:
        return None


def list_groups() -> list[dict]:
    mod = _load_packs()
    if mod is not None:
        try:
            return mod.list_groups()
        except Exception:
            pass
    return [{"id": "neutral", "label": "Neutral · Safe Fallback", "ready": True}]


def list_refs_for_group(group: str) -> list[dict]:
    mod = _load_packs()
    if mod is not None:
        try:
            return mod.list_refs_for_group(group)
        except Exception:
            pass
    return [{"id": "neutral", "label": "Neutral · Host Fallback (Install multimind-design-dna)"}]


def get_theme_pack_css(group: str) -> str:
    mod = _load_packs()
    if mod is not None:
        try:
            return mod.get_theme_pack_css(group)
        except Exception:
            pass
    return "@import url('/static/themes/base.css');\n/* Neutral fallback when multimind-design-dna is absent */\n"


def get_ui_copy(group: str, ref: str, place: str) -> dict:
    mod = _load_packs()
    if mod is not None:
        try:
            return mod.get_ui_copy(group, ref, place)
        except Exception:
            pass
    return {
        "dom_mode": "neutral",
        "submode": "neutral",
        "title": "MultiMind",
        "mechanism_tag": "NEUTRAL FALLBACK",
        "directive": "Boring safe neutral presentation when private Design-DNA is absent",
        "bilingual_pair": False,
        "layout_variant": "balanced",
        "density": "balanced",
        "frame_style": "sharp-grid",
        "accent_primary": "#334155",
        "accent_secondary": "#475569",
        "body_font": "\"Inter\", system-ui, sans-serif",
        "head_font": "\"Space Grotesk\", sans-serif",
        "grid_gap": "12px",
        "panel_pad": "14px",
        "panel_radius": "4px",
        "crest": "MM",
        "subtitle": "MULTIMIND HOST",
        "status": "ONLINE",
        "sessions": "SESSIONS",
        "send": "SEND",
        "placeholder": "Write your prompt...",
        "vista": place.title(),
        "side_stamp": "MULTIMIND",
        "use_jp_date": False,
    }


def resolve_music_plan(group: str, ref: str, arch: str) -> Optional[dict]:
    mod = _load_packs()
    if mod is not None:
        try:
            return mod.resolve_music_plan(group, ref, arch)
        except Exception:
            pass
    return None


def get_group_template_source(group: str) -> Optional[str]:
    mod = _load_packs()
    if mod is not None and hasattr(mod, "get_group_template_source"):
        try:
            return mod.get_group_template_source(group)
        except Exception:
            pass
    return None


def list_places_for_selection(group: str, ref: str, fallback: Optional[list[dict]] = None) -> list[dict]:
    mod = _load_packs()
    if mod is not None and hasattr(mod, "list_places_for_selection"):
        try:
            return mod.list_places_for_selection(group, ref)
        except Exception:
            pass
    return fallback or [{"id": "mountain", "label": "Mountain"}, {"id": "city", "label": "City"}]
