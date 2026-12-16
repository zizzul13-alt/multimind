"""Neutral FastAPI Host for MultiMind: Login -> Theme Selector -> Workspace.

Private theme packs are loaded strictly through ui.web_pack_bridge.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import Cookie, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from core.application import ApplicationRuntime, ChatRequest, MultiMindApplication
from ui import web_pack_bridge

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="MultiMind", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

ARCHITECTURES = [
    {"id": "minimal_saas", "label": "Minimal SaaS (Lapang & Fokus)"},
    {"id": "chat_first", "label": "Chat First (Kolom Tunggal)"},
    {"id": "command_center", "label": "Command Center (3 Panel Taktis)"},
    {"id": "ai_workspace", "label": "AI Workspace (Studio IDE)"},
    {"id": "ai_research_lab", "label": "AI Research Lab (Panel Riset & Tabel)"},
    {"id": "agent_canvas", "label": "Agent Canvas (Papan Kartu)"},
    {"id": "terminal_hacker", "label": "Terminal Hacker (Console)"},
]

PLACES = [
    {"id": "mountain", "label": "Mountain · Pegunungan"},
    {"id": "forest", "label": "Forest · Hutan Bambu"},
    {"id": "beach", "label": "Beach · Pesisir"},
    {"id": "city", "label": "City · Kota"},
    {"id": "train", "label": "Train · Stasiun"},
    {"id": "shrine", "label": "Shrine · Kuil"},
    {"id": "garden", "label": "Garden · Taman"},
    {"id": "onsen", "label": "Onsen · Pemandian"},
]


def _get_app(user_id: str) -> MultiMindApplication:
    runtime = ApplicationRuntime()
    db_factory = None
    try:
        from database.manager import get_database_manager
        safe_uid = "".join(c for c in (user_id or "guest") if c.isalnum() or c in "-_") or "guest"
        db_factory = lambda: get_database_manager(safe_uid)
    except Exception:
        db_factory = None
    return MultiMindApplication(runtime=runtime, db_factory=db_factory)


_FALLBACK_SESSIONS: dict[str, list[dict]] = {}


def _list_sessions_safe(user_id: str) -> list[dict]:
    try:
        return _get_app(user_id).list_sessions()
    except Exception:
        return _FALLBACK_SESSIONS.setdefault(user_id, [{"id": "default", "name": "Sesi Awal"}])


@app.get("/_health")
async def health():
    return JSONResponse({"status": "ok", "host": "multimind-web"})


@app.get("/theme-pack/{group}.css")
async def theme_pack_css(group: str):
    css = web_pack_bridge.get_theme_pack_css(group)
    return Response(content=css, media_type="text/css")


@app.get("/")
async def root(mm_user: Optional[str] = Cookie(default=None)):
    if not mm_user:
        return RedirectResponse("/login", status_code=302)
    return RedirectResponse("/selector", status_code=302)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
        {
            "time": "dawn",
            "ui": web_pack_bridge.get_ui_copy("country", "cw03", "mountain"),
            "theme_css": "/theme-pack/country.css",
            "music_plan": None,
        },
    )


@app.post("/login")
async def login_submit(username: str = Form(...), time_band: str = Form("dawn")):
    clean = "".join(c for c in username.strip() if c.isalnum() or c in "-_")[:32] or "traveler"
    resp = RedirectResponse(f"/selector?time={time_band}", status_code=302)
    resp.set_cookie("mm_user", clean, httponly=True, samesite="lax")
    return resp


@app.get("/logout")
async def logout():
    resp = RedirectResponse("/login", status_code=302)
    resp.delete_cookie("mm_user")
    return resp


@app.get("/selector", response_class=HTMLResponse)
async def selector_page(
    request: Request,
    mm_user: Optional[str] = Cookie(default=None),
    group: str = "country",
    ref: str = "cw03",
    arch: str = "minimal_saas",
    place: str = "mountain",
    time: str = "auto",
):
    if not mm_user:
        return RedirectResponse("/login", status_code=302)
    groups = web_pack_bridge.list_groups()
    chosen_group = group if any(g["id"] == group for g in groups) else groups[0]["id"]
    refs = web_pack_bridge.list_refs_for_group(chosen_group)
    chosen_ref = ref if any(r["id"] == ref for r in refs) else refs[0]["id"]
    places = web_pack_bridge.list_places_for_selection(chosen_group, chosen_ref, PLACES)
    chosen_place = place if any(p["id"] == place for p in places) else places[0]["id"]
    return templates.TemplateResponse(
        request,
        "selector.html",
        {
            "user": mm_user,
            "groups": groups,
            "refs": refs,
            "architectures": ARCHITECTURES,
            "places": places,
            "group": chosen_group,
            "ref": chosen_ref,
            "arch": arch,
            "place": chosen_place,
            "time": time,
            "ui": web_pack_bridge.get_ui_copy(chosen_group, chosen_ref, chosen_place),
            "theme_css": f"/theme-pack/{chosen_group}.css",
            "music_plan": web_pack_bridge.resolve_music_plan(chosen_group, chosen_ref, arch),
        },
    )


@app.get("/api/refs", response_class=HTMLResponse)
async def api_refs(group: str = "country"):
    refs = web_pack_bridge.list_refs_for_group(group)
    opts = "".join(f'<option value="{r["id"]}">{r["label"]}</option>' for r in refs)
    return HTMLResponse(opts)




@app.get("/preview", response_class=HTMLResponse)
async def preview_matrix(
    request: Request,
    mm_user: Optional[str] = Cookie(default=None),
    group: str = "country",
    ref: str = "cw03",
    arch: str = "minimal_saas",
    place: str = "mountain",
    time: str = "auto",
):
    if not mm_user:
        return RedirectResponse("/login", status_code=302)
    groups = web_pack_bridge.list_groups()
    matrix = []
    total_refs = 0
    for g in groups:
        refs = web_pack_bridge.list_refs_for_group(g["id"])
        items = []
        for r in refs:
            items.append({
                "id": r["id"],
                "label": r["label"],
                "profile": web_pack_bridge.get_ui_copy(g["id"], r["id"], place),
            })
        total_refs += len(items)
        matrix.append({"group": g, "items": items})
    return templates.TemplateResponse(
        request,
        "preview.html",
        {
            "user": mm_user,
            "group": group,
            "ref": ref,
            "arch": arch,
            "place": place,
            "time": time,
            "architectures": ARCHITECTURES,
            "places": PLACES,
            "matrix": matrix,
            "total_refs": total_refs,
            "ui": web_pack_bridge.get_ui_copy(group, ref, place),
            "theme_css": f"/theme-pack/{group}.css",
            "music_plan": None,
        },
    )

@app.get("/workspace", response_class=HTMLResponse)
async def workspace_page(
    request: Request,
    mm_user: Optional[str] = Cookie(default=None),
    group: str = "country",
    ref: str = "cw03",
    arch: str = "minimal_saas",
    place: str = "mountain",
    time: str = "auto",
    session_id: Optional[str] = None,
):
    if not mm_user:
        return RedirectResponse("/login", status_code=302)
    sessions = _list_sessions_safe(mm_user)
    active_sid = session_id or (sessions[0]["id"] if sessions else "default")
    chats = []
    try:
        chats = _get_app(mm_user).get_session_chats(active_sid, limit=30)
    except Exception:
        chats = []
    ctx = {
        "request": request,
        "user": mm_user,
        "group": group,
        "ref": ref,
        "arch": arch,
        "place": place,
        "time": time,
        "sessions": sessions,
        "active_sid": active_sid,
        "chats": chats,
        "ui": web_pack_bridge.get_ui_copy(group, ref, place),
        "theme_css": f"/theme-pack/{group}.css",
        "music_plan": web_pack_bridge.resolve_music_plan(group, ref, arch),
    }
    group_tpl_src = web_pack_bridge.get_group_template_source(group)
    if group_tpl_src:
        rendered = templates.env.from_string(group_tpl_src).render(**ctx)
        return HTMLResponse(rendered)
    tpl = f"archs/{arch}.html" if (BASE_DIR / f"templates/archs/{arch}.html").exists() else "archs/minimal_saas.html"
    return templates.TemplateResponse(request, tpl, ctx)


@app.post("/sessions", response_class=HTMLResponse)
async def create_session(
    request: Request,
    mm_user: Optional[str] = Cookie(default=None),
    name: str = Form("Sesi Baru"),
):
    uid = mm_user or "traveler"
    clean_name = (name or "Sesi Baru").strip()[:60]
    try:
        _get_app(uid).create_session(clean_name, mode="coding")
    except Exception:
        _FALLBACK_SESSIONS.setdefault(uid, []).insert(0, {"id": f"local-{len(_FALLBACK_SESSIONS.get(uid, [])) + 1}", "name": clean_name})
    sessions = _list_sessions_safe(uid)
    return templates.TemplateResponse(
        request,
        "partials/session_list.html",
        {"sessions": sessions, "active_sid": sessions[0]["id"] if sessions else "default"},
    )


@app.post("/chat", response_class=HTMLResponse)
async def send_chat(
    request: Request,
    mm_user: Optional[str] = Cookie(default=None),
    prompt: str = Form(...),
    session_id: Optional[str] = Form(None),
):
    uid = mm_user or "traveler"
    clean_prompt = prompt.strip()
    if not clean_prompt:
        return HTMLResponse("")
    try:
        res = _get_app(uid).execute_chat(
            ChatRequest(
                original_prompt=clean_prompt,
                session_id=session_id,
                context_mode="continue" if session_id else "standalone",
            )
        )
        answer = res.final_answer or f"[{res.status}] " + "; ".join(res.warnings or ["Belum ada API key provider aktif di environment."])
        meta = f"tokens: {res.tokens} · status: {res.status}"
    except Exception as exc:
        answer = f"Backend MultiMind terhubung, tapi provider AI belum dikonfigurasi ({exc})."
        meta = "status: no-provider"

    return templates.TemplateResponse(
        request,
        "partials/chat_turn.html",
        {"prompt": clean_prompt, "answer": answer, "meta": meta},
    )
