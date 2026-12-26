import os
import streamlit as st

from backend.odoo_client import OdooConfig, OdooLegalClient
from backend.rag_agent import ImmigrationRAGAgent
from backend.scenarios import SCENARIOS

st.set_page_config(page_title="LegalAI.it — Immigrazione", page_icon="⚖️", layout="wide")

st.markdown(
    """
    <style>
        .stApp { background-color: #FFFFFF; color: #0B1220; }
        [data-testid="stSidebar"] { background-color: #0B1220; color: #FFFFFF; }
        [data-testid="stSidebar"] * { color: #FFFFFF; }
        .legal-header {
            border-bottom: 2px solid #0B1220;
            padding-bottom: 12px;
            margin-bottom: 18px;
        }
        .legal-badge {
            display: inline-block;
            background: #1D4ED8;
            color: #FFFFFF;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
        }
        .stButton > button {
            background-color: #1D4ED8;
            color: #FFFFFF;
            border: none;
            border-radius: 6px;
            font-weight: 600;
        }
        .stButton > button:hover { background-color: #1E40AF; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "vectordb" not in st.session_state:
    st.session_state.vectordb = None
if "pdf_names" not in st.session_state:
    st.session_state.pdf_names = []
if "odoo_case_id" not in st.session_state:
    st.session_state.odoo_case_id = None

with st.sidebar:
    st.markdown("### LegalAI.it")
    st.caption("Diritto dell'Immigrazione • Studio Legale")

    scenario_key = st.selectbox(
        "Scenario (stile AILawyer.be)",
        options=list(SCENARIOS.keys()),
        format_func=lambda k: SCENARIOS[k].title,
    )
    scenario = SCENARIOS[scenario_key]

    st.divider()
    st.markdown("**Pratica & Odoo**")
    case_ref = st.text_input("Riferimento pratica", value="IMM-2026-001")
    client_name = st.text_input("Assistito (iniziali/anonimizzato)", value="M.R.")
    questura = st.text_input("Questura / Prefettura", value="Torino")
    deadline = st.text_input("Scadenza (YYYY-MM-DD)", value="")

    odoo_url = st.text_input("Odoo URL", value=os.getenv("ODOO_URL", "http://localhost:8069"))
    odoo_db = st.text_input("Odoo DB", value=os.getenv("ODOO_DB", "odoo"))
    odoo_user = st.text_input("Odoo User", value=os.getenv("ODOO_USER", "admin"))
    odoo_pass = st.text_input("Odoo Password / API Key", type="password", value=os.getenv("ODOO_PASS", ""))

    if st.button("Sincronizza Pratica su Odoo", use_container_width=True):
        try:
            client = OdooLegalClient(OdooConfig(odoo_url, odoo_db, odoo_user, odoo_pass))
            case_id = client.ensure_case(
                reference=case_ref,
                client_name=client_name,
                scenario_key=scenario_key,
                questura_city=questura,
                deadline_date=deadline.strip() or None,
                pdf_filenames=st.session_state.pdf_names,
            )
            st.session_state.odoo_case_id = case_id
            st.success(f"Pratica sincronizzata (ID Odoo: {case_id})")
        except Exception as exc:
            st.error(f"Errore Odoo: {exc}")

st.markdown(
    """
    <div class="legal-header">
        <span class="legal-badge">ITALIA • DIRITTO DELL'IMMIGRAZIONE</span>
        <h1 style="margin:6px 0 2px 0;">LegalAI.it — Agente Legale &amp; PDF RAG</h1>
        <p style="margin:0;color:#475569;">Analisi documentale PDF, checklist per scenario, bozze atti e sincronizzazione Odoo.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_chat, col_tools = st.columns([2.1, 1])

with col_tools:
    st.subheader("Checklist Scenario")
    st.caption(scenario.normative_focus)
    for item in scenario.checklist:
        st.checkbox(item, key=f"chk_{scenario_key}_{item}")

    st.divider()
    st.subheader("Carica PDF della Pratica")
    uploaded_pdfs = st.file_uploader("Verbali, preavvisi, CUD, ricevute", type=["pdf"], accept_multiple_files=True)
    if st.button("Indicizza PDF con LangChain", use_container_width=True):
        if not uploaded_pdfs:
            st.warning("Seleziona almeno un file PDF.")
        else:
            agent = ImmigrationRAGAgent()
            vdb, names = agent.ingest_pdfs(case_key=case_ref, uploaded_files=uploaded_pdfs)
            st.session_state.vectordb = vdb
            st.session_state.pdf_names = names
            st.success(f"Indicizzati {len(names)} PDF: {', '.join(names)}")

    st.divider()
    st.subheader("Genera Bozza Diffida / Istanza")
    facts_input = st.text_area("Fatti essenziali", height=90, placeholder="Es. Kit inviato il..., nessun appuntamento...")
    if st.button("Genera Bozza", use_container_width=True):
        agent = ImmigrationRAGAgent()
        draft = agent.draft_letter(scenario_key, case_ref, questura, facts_input)
        st.text_area("Bozza (da verificare)", value=draft, height=220)

with col_chat:
    st.subheader("Chat Conversazionale sul Fascicolo")
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("citations"):
                st.caption(f"Fonti:\n{m['citations']}")

    prompt_text = st.chat_input("Chiedi requisiti, termini, incongruenze nei PDF o strategia...")
    if prompt_text:
        st.session_state.messages.append({"role": "user", "content": prompt_text})
        with st.chat_message("user"):
            st.markdown(prompt_text)

        agent = ImmigrationRAGAgent()
        history_pairs = [
            (m["role"], m["content"]) for m in st.session_state.messages[:-1]
        ]
        answer, citations = agent.chat(
            question=prompt_text,
            scenario_key=scenario_key,
            chat_history=history_pairs,
            vectordb=st.session_state.vectordb,
        )

        st.session_state.messages.append({"role": "assistant", "content": answer, "citations": citations})
        with st.chat_message("assistant"):
            st.markdown(answer)
            st.caption(f"Fonti:\n{citations}")

        if st.session_state.odoo_case_id:
            try:
                client = OdooLegalClient(OdooConfig(odoo_url, odoo_db, odoo_user, odoo_pass))
                client.log_message(st.session_state.odoo_case_id, "user", prompt_text)
                client.log_message(st.session_state.odoo_case_id, "assistant", answer, citations)
            except Exception as exc:
                st.warning(f"Chat non salvata su Odoo: {exc}")
