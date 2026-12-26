from odoo import fields, models


class LegalAICase(models.Model):
    _name = "legalai.case"
    _description = "Pratica Immigrazione LegalAI.it"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(string="Riferimento Pratica", required=True, tracking=True)
    client_name = fields.Char(string="Assistito (Anonimizzato/Nome)", required=True, tracking=True)
    partner_id = fields.Many2one("res.partner", string="Contatto / Studio")
    scenario_key = fields.Selection(
        [
            ("lavoro_subordinato", "Lavoro Subordinato / Flussi"),
            ("ricongiungimento", "Ricongiungimento Familiare"),
            ("conversione", "Conversione Permesso"),
            ("lungo_periodo", "Permesso UE Lungo Periodo"),
            ("protezione_asilo", "Protezione Internazionale / Ricorso"),
            ("cittadinanza", "Cittadinanza Italiana"),
            ("carta_blu_ue", "Carta Blu UE"),
            ("diniego_accesso_atti", "Rigetto / Diffida / Accesso agli Atti"),
        ],
        string="Scenario Immigrazione",
        required=True,
        default="lavoro_subordinato",
        tracking=True,
    )
    questura_city = fields.Char(string="Questura / Prefettura competente")
    deadline_date = fields.Date(string="Scadenza Critica", tracking=True)
    stage = fields.Selection(
        [
            ("intake", "Intake"),
            ("docs", "Raccolta Documenti"),
            ("submitted", "Depositata / Kit"),
            ("appeal", "Ricorso / Diffida"),
            ("closed", "Chiusa"),
        ],
        string="Stato",
        default="intake",
        tracking=True,
    )
    summary = fields.Text(string="Sintesi Fattuale e Rischio")
    pdf_filenames = fields.Text(string="PDF Indicizzati")
    message_ids = fields.One2many("legalai.message", "case_id", string="Storico Chat AI")


class LegalAIMessage(models.Model):
    _name = "legalai.message"
    _description = "Messaggio Chat RAG LegalAI.it"
    _order = "create_date asc"

    case_id = fields.Many2one("legalai.case", string="Pratica", required=True, ondelete="cascade")
    role = fields.Selection([("user", "Utente"), ("assistant", "Assistente AI")], required=True)
    content = fields.Text(string="Contenuto", required=True)
    citations = fields.Text(string="Fonti / Estratti PDF")
