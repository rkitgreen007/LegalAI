from dataclasses import dataclass


@dataclass(frozen=True)
class ImmigrationScenario:
    key: str
    title: str
    normative_focus: str
    checklist: list[str]
    prompt_hint: str


SCENARIOS: dict[str, ImmigrationScenario] = {
    "lavoro_subordinato": ImmigrationScenario(
        key="lavoro_subordinato",
        title="Permesso per lavoro subordinato (Decreto Flussi / Nulla Osta)",
        normative_focus="D.Lgs. 286/1998 (T.U. Immigrazione), D.P.R. 394/1999, circolari Ministero dell'Interno.",
        checklist=["Nulla osta SUI", "Proposta di contratto di soggiorno", "Passaporto valido", "Marca da bollo e ricevuta kit"],
        prompt_hint="Verifica coerenza tra contratto, quote, tempistiche di convocazione SUI e requisiti per la firma del contratto.",
    ),
    "ricongiungimento": ImmigrationScenario(
        key="ricongiungimento",
        title="Ricongiungimento familiare (art. 29 T.U.)",
        normative_focus="Art. 29 D.Lgs. 286/1998, idoneità alloggiativa, reddito minimo parametrato all'assegno sociale.",
        checklist=["Certificato idoneità alloggiativa", "CUD/730 o bilancio", "Documenti stato civile apostillati/tradotti", "Nulla osta Sportello Unico"],
        prompt_hint="Controlla soglie reddituali, legame parentale, legalizzazione/traduzione giurata e termini del procedimento.",
    ),
    "conversione": ImmigrationScenario(
        key="conversione",
        title="Conversione del permesso di soggiorno",
        normative_focus="Art. 6 e art. 14 D.Lgs. 286/1998, disponibilità quote conversione.",
        checklist=["Permesso originario in corso o in rinnovo", "Contratto di lavoro / DURC", "Documentazione reddituale"],
        prompt_hint="Evidenzia limiti di conversione, eventuale necessità di rientro nelle quote e continuità del soggiorno.",
    ),
    "lungo_periodo": ImmigrationScenario(
        key="lungo_periodo",
        title="Permesso UE per soggiornanti di lungo periodo",
        normative_focus="Art. 9 D.Lgs. 286/1998, requisito quinquennale, test lingua italiana A2.",
        checklist=["5 anni di soggiorno regolare", "Reddito >= assegno sociale", "Certificato/test A2", "Casellario e carichi pendenti"],
        prompt_hint="Verifica interruzioni del soggiorno, esenzioni dal test A2 e cause ostative.",
    ),
    "protezione_asilo": ImmigrationScenario(
        key="protezione_asilo",
        title="Protezione internazionale / asilo e ricorso",
        normative_focus="D.Lgs. 251/2007, D.Lgs. 25/2008, termini per ricorso davanti al Tribunale (Sezione Immigrazione).",
        checklist=["Verbale Commissione Territoriale", "Provvedimento di diniego e data notifica", "Documenti probatori / mediche"],
        prompt_hint="Prioritizza il calcolo perentorio dei termini di impugnazione e la distinzione tra status, sussidiaria e protezione complementare.",
    ),
    "cittadinanza": ImmigrationScenario(
        key="cittadinanza",
        title="Cittadinanza italiana (residenza o matrimonio)",
        normative_focus="L. 91/1992, portale ALI Ministero dell'Interno, certificato B1 cittadinanza.",
        checklist=["Certificazione B1", "Estratto atto di nascita", "Certificati penali esteri", "Ricevuta contributo 250 EUR"],
        prompt_hint="Controlla requisiti temporali, validità dei certificati penali e possibili preavvisi di rigetto ex art. 10-bis L. 241/1990.",
    ),
    "carta_blu_ue": ImmigrationScenario(
        key="carta_blu_ue",
        title="Carta Blu UE (lavoratori altamente qualificati)",
        normative_focus="Art. 27-quater D.Lgs. 286/1998 e recepimento Direttiva (UE) 2021/1883.",
        checklist=["Titolo di studio terziario o qualifiche", "Retribuzione conforme soglia", "Contratto/offerta vincolante"],
        prompt_hint="Verifica requisiti professionali, mobilità intra-UE e coerenza con la proposta lavorativa.",
    ),
    "diniego_accesso_atti": ImmigrationScenario(
        key="diniego_accesso_atti",
        title="Rigetto, ritardo Questura, diffida e accesso agli atti",
        normative_focus="L. 241/1990 (art. 2, 10-bis, 22 ss.), TAR / Giudice Ordinario a seconda della materia.",
        checklist=["Ricevuta postale / CUI", "Eventuale preavviso di rigetto", "Storico solleciti PEC"],
        prompt_hint="Distingui tra istanza di accesso agli atti, diffida/messa in mora per silenzio inadempimento e giurisdizione competente.",
    ),
}
