import xmlrpc.client
from dataclasses import dataclass


@dataclass
class OdooConfig:
    url: str
    db: str
    username: str
    password: str


class OdooLegalClient:
    def __init__(self, cfg: OdooConfig) -> None:
        self.cfg = cfg
        self.common = xmlrpc.client.ServerProxy(f"{cfg.url}/xmlrpc/2/common")
        self.models = xmlrpc.client.ServerProxy(f"{cfg.url}/xmlrpc/2/object")
        self.uid: int | None = None

    def authenticate(self) -> int:
        uid = self.common.authenticate(self.cfg.db, self.cfg.username, self.cfg.password, {})
        if not uid:
            raise RuntimeError("Autenticazione Odoo fallita. Controlla URL, DB, utente o API key.")
        self.uid = uid
        return uid

    def ensure_case(
        self,
        reference: str,
        client_name: str,
        scenario_key: str,
        questura_city: str = "",
        deadline_date: str | None = None,
        summary: str = "",
        pdf_filenames: list[str] | None = None,
    ) -> int:
        if not self.uid:
            self.authenticate()

        existing_ids = self.models.execute_kw(
            self.cfg.db,
            self.uid,
            self.cfg.password,
            "legalai.case",
            "search",
            [[["name", "=", reference]]],
        )
        vals = {
            "name": reference,
            "client_name": client_name,
            "scenario_key": scenario_key,
            "questura_city": questura_city,
            "summary": summary,
            "pdf_filenames": ", ".join(pdf_filenames or []),
        }
        if deadline_date:
            vals["deadline_date"] = deadline_date

        if existing_ids:
            case_id = existing_ids[0]
            self.models.execute_kw(
                self.cfg.db, self.uid, self.cfg.password, "legalai.case", "write", [[case_id], vals]
            )
            return case_id

        return self.models.execute_kw(
            self.cfg.db, self.uid, self.cfg.password, "legalai.case", "create", [vals]
        )

    def log_message(self, case_id: int, role: str, content: str, citations: str = "") -> int:
        if not self.uid:
            self.authenticate()
        return self.models.execute_kw(
            self.cfg.db,
            self.uid,
            self.cfg.password,
            "legalai.message",
            "create",
            [{"case_id": case_id, "role": role, "content": content, "citations": citations}],
        )
