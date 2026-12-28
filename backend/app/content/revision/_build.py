"""Tiny builders for revision-sheet content.

A sheet is a list of sections; each section has a heading and items. An item
is either a short point (``P``) or a formula / format (``F``) that the UI
shows in a monospace block. Formulas may contain newlines for layouts such
as the journal or the balance sheet.
"""

from __future__ import annotations


def P(text: str) -> dict:
    return {"kind": "point", "text": text}


def F(text: str) -> dict:
    return {"kind": "formula", "text": text}


def sheet(
    module_slug: str,
    title: str,
    summary: str,
    sections: list[tuple[str, list[dict]]],
    tags: list[str] | None = None,
) -> dict:
    items = [item for _, entries in sections for item in entries]
    return {
        "module_slug": module_slug,
        "title": title,
        "summary": summary,
        "tags": list(tags or []),
        "sections": [{"heading": heading, "items": entries} for heading, entries in sections],
        "item_count": len(items),
    }
