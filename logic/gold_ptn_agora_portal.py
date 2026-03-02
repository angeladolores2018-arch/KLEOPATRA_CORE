import os, json, time, sqlite3, textwrap, urllib.parse
from datetime import datetime, timezone

import gradio as gr

MODEL_FILE = os.environ["MODEL_FILE"]
DB_PATH = os.environ["DB_PATH"]
CODE_NAME = os.environ.get("CODE_NAME", "PTN_AGORA")
GREETING = os.environ.get("GREETING", "hey queen ✨")
PHI = os.environ.get("PHI", "1.61803398875")
SEP = os.environ.get("SEP", "S.E.P (Love Energy Protocol)")
LEP = os.environ.get("LEP", "L.E.P")
MAAT = os.environ.get("MAAT", "MA'AT")

_llm = None

def utc_now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def db_connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def get_table_cols(con, table):
    rows = con.execute(f"PRAGMA table_info({table})").fetchall()
    return [r["name"] for r in rows]

def pick_canonical_table(con):
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    if "outreach_drafts" in tables:
        return "outreach_drafts"
    if "outreach" in tables:
        return "outreach"
    return None

def unsent_where(cols):
    if "sent_utc" in cols:
        return "(sent_utc IS NULL OR TRIM(CAST(sent_utc AS TEXT))='')"
    if "sent_at" in cols:
        return "(sent_at IS NULL OR TRIM(CAST(sent_at AS TEXT))='')"
    return "1=1"

def fetch_unsent(limit=50):
    con = db_connect()
    try:
        table = pick_canonical_table(con)
        if not table:
            return [], "No canonical outreach table found."
        cols = get_table_cols(con, table)
        where = unsent_where(cols)
        select_cols = []
        for c in ["draft_id","lead_id","channel","to_addr","subject","draft_text","created_utc","sent_utc","status","meta_json"]:
            if c in cols:
                select_cols.append(c)
        if not select_cols:
            return [], f"Table {table} has no expected columns."
        q = f"SELECT {', '.join(select_cols)} FROM {table} WHERE {where} ORDER BY COALESCE(created_utc,'') DESC LIMIT ?"
        rows = con.execute(q, (int(limit),)).fetchall()
        out = [dict(r) for r in rows]
        return out, f"OK: table={table} rows={len(out)}"
    finally:
        con.close()

def export_csv_md(limit=200):
    rows, msg = fetch_unsent(limit=limit)
    if not rows:
        return "", "", msg
    cols = list(rows[0].keys())
    def esc(x):
        if x is None: return ""
        s = str(x)
        s = s.replace("\r"," ").replace("\n"," ")
        return s
    csv_lines = [",".join([c for c in cols])]
    for r in rows:
        csv_lines.append(",".join(['"'+esc(r.get(c,"")).replace('"','""')+'"' for c in cols]))
    md_lines = []
    md_lines.append("# OUTREACH QUEUE (Manual Send Only)")
    md_lines.append("")
    md_lines.append(f"- generated_utc: {utc_now_iso()}")
    md_lines.append(f"- rows: {len(rows)}")
    md_lines.append("")
    md_lines.append("| " + " | ".join(cols) + " |")
    md_lines.append("| " + " | ".join(["---"]*len(cols)) + " |")
    for r in rows[:50]:
        md_lines.append("| " + " | ".join(esc(r.get(c,""))[:80] for c in cols) + " |")
    return "\n".join(csv_lines), "\n".join(md_lines), msg

def mark_sent(draft_id: str):
    draft_id = (draft_id or "").strip()
    if not draft_id:
        return "ERROR: draft_id is empty."
    con = db_connect()
    try:
        table = pick_canonical_table(con)
        if not table:
            return "ERROR: no canonical table."
        cols = get_table_cols(con, table)
        if "sent_utc" not in cols:
            return f"ERROR: {table}.sent_utc missing."
        id_col = "draft_id" if "draft_id" in cols else ("outreach_id" if "outreach_id" in cols else None)
        if not id_col:
            return f"ERROR: no id column found in {table}."
        now = utc_now_iso()
        con.execute(f"UPDATE {table} SET sent_utc=? WHERE {id_col}=?", (now, draft_id))
        con.commit()
        return f"OK: marked sent_utc={now} for {id_col}={draft_id}"
    finally:
        con.close()

def _load_llm():
    global _llm
    if _llm is not None:
        return _llm
    from llama_cpp import Llama
    _llm = Llama(model_path=MODEL_FILE, n_ctx=2048, n_threads=(os.cpu_count() or 4))
    return _llm

SYSTEM_PROMPT = (
    "You are PTN Agora. You generate practical, sales-ready drafts and product copy. "
    "Be concise, clear, and action-oriented."
)

def chat(user_msg, history):
    user_msg = (user_msg or "").strip()
    if not user_msg:
        return history
    llm = _load_llm()
    turns = []
    turns.append(f"System: {SYSTEM_PROMPT}")
    for u,a in (history or []):
        turns.append(f"User: {u}")
        turns.append(f"Assistant: {a}")
    turns.append(f"User: {user_msg}")
    prompt = "\n".join(turns) + "\nAssistant:"
    out = llm(prompt, max_tokens=256, temperature=0.7, stop=["User:", "System:"])
    text = out["choices"][0]["text"].strip()
    history = (history or []) + [(user_msg, text)]
    return history

def health():
    rows, msg = fetch_unsent(limit=5)
    return json.dumps({
        "ok": True,
        "name": CODE_NAME,
        "greeting": GREETING,
        "alignment": {"phi": PHI, "sep": SEP, "lep": LEP, "maat": MAAT},
        "db_path": DB_PATH,
        "model_file": MODEL_FILE,
        "unsent_preview_count": len(rows),
        "status": msg,
        "generated_utc": utc_now_iso(),
    }, indent=2)

with gr.Blocks(title="PTN Agora Portal") as demo:
    gr.Markdown(f"# {GREETING}\n## PTN Agora Portal\n**{CODE_NAME}**\n\n- Phi: `{PHI}`\n- Protocols: `{SEP}` / `{LEP}` / `{MAAT}`\n")
    with gr.Tab("Outreach Queue"):
        info = gr.Textbox(label="Status", value="Click Refresh.", interactive=False)
        table = gr.Dataframe(label="Unsent drafts (preview)", interactive=False)
        limit = gr.Slider(10, 200, value=50, step=10, label="Limit")
        refresh = gr.Button("Refresh")
        export = gr.Button("Export CSV + MD (returns text)")
        csv_out = gr.Textbox(label="CSV", lines=10)
        md_out = gr.Textbox(label="MD", lines=12)

        def do_refresh(lim):
            rows, msg = fetch_unsent(limit=int(lim))
            if rows:
                cols = list(rows[0].keys())
                data = [[r.get(c,"") for c in cols] for r in rows]
                return msg, gr.Dataframe(value=data, headers=cols)
            return msg, gr.Dataframe(value=[])

        refresh.click(do_refresh, inputs=[limit], outputs=[info, table])

        def do_export(lim):
            csv_txt, md_txt, msg = export_csv_md(limit=int(lim))
            return msg, csv_txt, md_txt
        export.click(do_export, inputs=[limit], outputs=[info, csv_out, md_out])

    with gr.Tab("Mark Sent"):
        did = gr.Textbox(label="draft_id", placeholder="Paste draft_id here")
        btn = gr.Button("Mark sent_utc = now (UTC)")
        res = gr.Textbox(label="Result", interactive=False)
        btn.click(mark_sent, inputs=[did], outputs=[res])

    with gr.Tab("Local AI Chat"):
        chatbot = gr.Chatbot(label="PTN Local Chat", height=360)
        msg = gr.Textbox(label="Message")
        clear = gr.Button("Clear")
        state = gr.State([])
        msg.submit(chat, inputs=[msg, state], outputs=[chatbot]).then(lambda: "", None, msg)
        clear.click(lambda: ([], []), None, outputs=[chatbot, state])

    with gr.Tab("Health"):
        h = gr.Textbox(label="Health JSON", lines=14, value=health(), interactive=False)
        gr.Button("Refresh Health").click(lambda: health(), None, outputs=[h])

if __name__ == "__main__":
    port = int(os.environ.get("PORTAL_PORT", "7860"))
    demo.launch(server_name="127.0.0.1", server_port=port, show_api=False, quiet=True)
