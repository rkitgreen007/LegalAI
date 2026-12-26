import os
import tempfile
from typing import Any

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.scenarios import SCENARIOS


def _format_docs(docs: list[Any]) -> str:
    blocks = []
    for i, d in enumerate(docs, start=1):
        src = d.metadata.get("source_file", d.metadata.get("source", "PDF"))
        page = d.metadata.get("page", "?")
        blocks.append(f"[{i}] ({src}, pag. {page}) {d.page_content.strip()}")
    return "\n\n".join(blocks)


class ImmigrationRAGAgent:
    def __init__(self, model_name: str = "gpt-4o-mini", persist_root: str = "./chroma_legalai") -> None:
        self.llm = ChatOpenAI(model=model_name, temperature=0.1)
        self.embeddings = OpenAIEmbeddings()
        self.persist_root = persist_root
        os.makedirs(self.persist_root, exist_ok=True)
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=180)

    def ingest_pdfs(self, case_key: str, uploaded_files: list[Any]) -> tuple[Chroma, list[str]]:
        all_docs = []
        filenames = []

        with tempfile.TemporaryDirectory() as tmpdir:
            for uf in uploaded_files:
                filenames.append(uf.name)
                tmp_path = os.path.join(tmpdir, uf.name)
                with open(tmp_path, "wb") as f:
                    f.write(uf.getbuffer())
                loader = PyPDFLoader(tmp_path)
                pages = loader.load()
                for p in pages:
                    p.metadata["source_file"] = uf.name
                    p.metadata["page"] = p.metadata.get("page", 0) + 1
                all_docs.extend(pages)

        chunks = self.splitter.split_documents(all_docs)
        collection_dir = os.path.join(self.persist_root, case_key)
        vectordb = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=collection_dir,
        )
        return vectordb, filenames

    def chat(
        self,
        question: str,
        scenario_key: str,
        chat_history: list[tuple[str, str]],
        vectordb: Chroma | None = None,
    ) -> tuple[str, str]:
        sc = SCENARIOS[scenario_key]
        system_prompt = (
            "Sei l'assistente AI di LegalAI.it per studi legali specializzati in diritto dell'immigrazione italiano. "
            "Rispondi sempre in italiano chiaro, tecnico e strutturato.\n"
            f"Scenario attivo: {sc.title}\n"
            f"Riferimenti normativi principali: {sc.normative_focus}\n"
            f"Indicazioni operative: {sc.prompt_hint}\n"
            "Regole: usa gli estratti PDF forniti quando presenti, cita sempre [n] fonte e pagina, segnala lacune documentali "
            "e ricorda che l'output è una bozza da validare da un avvocato iscritto all'Albo.\n\n"
            "Contesto PDF:\n{context}"
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{question}"),
            ]
        )

        formatted_history = [(role, msg) for role, msg in chat_history[-8:]]

        citations_text = "Nessun PDF indicizzato (risposta su scenario generale)."
        if vectordb is not None:
            retriever = vectordb.as_retriever(search_kwargs={"k": 4})
            docs = retriever.invoke(question)
            context_str = _format_docs(docs)
            citations_text = "\n".join(
                f"- {d.metadata.get('source_file', 'PDF')} (pag. {d.metadata.get('page', '?')})" for d in docs
            )
        else:
            context_str = "Nessun documento allegato."

        chain = (
            {
                "context": lambda _: context_str,
                "history": lambda _: formatted_history,
                "question": RunnablePassthrough(),
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )
        answer = chain.invoke(question)
        return answer, citations_text

    def draft_letter(self, scenario_key: str, client_ref: str, questura: str, facts: str) -> str:
        sc = SCENARIOS[scenario_key]
        prompt = ChatPromptTemplate.from_template(
            "Redigi una bozza formale in italiano di diffida / istanza di sollecito o accesso agli atti ex L. 241/1990 "
            "per lo scenario '{scenario}'.\n"
            "Riferimento pratica: {client_ref}\n"
            "Autorità destinataria: Questura / Prefettura di {questura}\n"
            "Fatti sintetici: {facts}\n"
            "Includi segnaposto [DA VERIFICARE] per protocollo, PEC e procura."
        )
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke(
            {"scenario": sc.title, "client_ref": client_ref, "questura": questura or "[Città]", "facts": facts}
        )
