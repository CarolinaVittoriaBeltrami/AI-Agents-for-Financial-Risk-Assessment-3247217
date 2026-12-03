"""Generate docs/Agent_B_publication_update.docx from a structured outline.

Standard library only (zipfile + string templates), no third-party packages.
Writes a minimal but valid OOXML package readable by Word/LibreOffice.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[0] / "Agent_B_publication_update.docx"

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

CORE = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>Agent B - Aggiornamento di pubblicazione</dc:title>
<dc:subject>VIX-based early warning of next-day S&amp;P 500 losses</dc:subject>
<dc:creator>Carolina Vittoria Beltrami</dc:creator>
<cp:lastModifiedBy>Carolina Vittoria Beltrami</cp:lastModifiedBy>
<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-22T10:10:00Z</dcterms:created>
<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-22T10:10:00Z</dcterms:modified>
</cp:coreProperties>"""

APP = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
<Application>Python stdlib OOXML writer</Application>
</Properties>"""

STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults>
<w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
<w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="it-IT"/>
</w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="0" w:after="240"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="280" w:after="120"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/>
<w:rPr><w:i/><w:color w:val="444444"/><w:sz w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/>
<w:pPr><w:ind w:left="425"/><w:pBdr><w:left w:val="single" w:sz="12" w:space="8" w:color="BFBFBF"/></w:pBdr></w:pPr>
<w:rPr><w:i/><w:color w:val="333333"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/>
<w:pPr><w:ind w:left="340"/><w:spacing w:after="60"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr></w:style>
<w:style w:type="table" w:styleId="Grid"><w:name w:val="Table Grid"/>
<w:tblPr><w:tblBorders>
<w:top w:val="single" w:sz="4" w:space="0" w:color="999999"/>
<w:left w:val="single" w:sz="4" w:space="0" w:color="999999"/>
<w:bottom w:val="single" w:sz="4" w:space="0" w:color="999999"/>
<w:right w:val="single" w:sz="4" w:space="0" w:color="999999"/>
<w:insideH w:val="single" w:sz="4" w:space="0" w:color="999999"/>
<w:insideV w:val="single" w:sz="4" w:space="0" w:color="999999"/>
</w:tblBorders></w:tblPr></w:style>
</w:styles>"""


def run(text: str, *, bold: bool = False, italic: bool = False, code: bool = False) -> str:
    rpr = ""
    if bold:
        rpr += "<w:b/>"
    if italic:
        rpr += "<w:i/>"
    if code:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
    rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(text: str, style: str = "Normal") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{run(text)}</w:p>'


def table(rows: list[list[str]], widths: list[int]) -> str:
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = [
        '<w:tbl><w:tblPr><w:tblStyle w:val="Grid"/><w:tblW w:w="0" w:type="auto"/>'
        '<w:tblLayout w:type="fixed"/></w:tblPr>',
        f"<w:tblGrid>{grid}</w:tblGrid>",
    ]
    for i, row in enumerate(rows):
        header = i == 0
        out.append("<w:tr>")
        if header:
            out.append("<w:trPr><w:tblHeader/></w:trPr>")
        for cell, w in zip(row, widths):
            shade = '<w:shd w:val="clear" w:color="auto" w:fill="EFEFEF"/>' if header else ""
            out.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shade}</w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:after="40"/></w:pPr>{run(cell, bold=header)}</w:p></w:tc>'
            )
        out.append("</w:tr>")
    out.append("</w:tbl>")
    out.append('<w:p><w:pPr><w:spacing w:after="120"/></w:pPr></w:p>')
    return "".join(out)


BODY: list[str] = []


def h1(t: str) -> None:
    BODY.append(para(t, "Heading1"))


def h2(t: str) -> None:
    BODY.append(para(t, "Heading2"))


def p(t: str) -> None:
    BODY.append(para(t))


def bullets(items: list[str]) -> None:
    for it in items:
        BODY.append(f'<w:p><w:pPr><w:spacing w:after="60"/><w:ind w:left="360" w:hanging="200"/></w:pPr>{run("• " + it)}</w:p>')


def quote(t: str) -> None:
    BODY.append(para(t, "Quote"))


def code(lines: list[str]) -> None:
    for ln in lines:
        BODY.append(para(ln, "Code"))


BODY.append(para("Agent B — Aggiornamento di pubblicazione", "Title"))
BODY.append(para("Repository privato e verifica remota · 22 novembre 2026", "Subtitle"))
BODY.append(
    para(
        "Questo documento è successivo al report storico "
        "Report_Agent_B_procedimento_risultati.docx e non lo sostituisce. "
        "Non aggiunge analisi, modelli, soglie o risultati: registra dove il pacchetto "
        "è pubblicato e che cosa è stato ricontrollato."
    )
)

h1("1. Cosa è stato pubblicato")
p(
    "Il pacchetto di consegna e verifica di Agent B è pubblicato in un repository GitHub privato, "
    "branch main, visibilità privata confermata via API GitHub."
)
BODY.append(
    table(
        [["Percorso", "Contenuto"], ["delivery/", "la consegna di 331 file, byte-identica all'archivio originale"],
         ["delivery/delivery_inventory.csv", "percorso, SHA-256 e dimensione di ogni file consegnato"],
         ["scripts/", "entrypoint di riproduzione, scritti ex novo per questa pubblicazione"],
         ["docs/", "snapshot dei risultati e questo aggiornamento"],
         ["README.md, REPRODUCIBILITY.md, PROVENANCE.md", "documentazione"],
         ["pyproject.toml, uv.lock", "ambiente congelato"]],
        [3000, 6000],
    )
)
p(
    "Nessun modello è stato riaddestrato, riselezionato, ricalibrato o risogliato durante l'assemblaggio "
    "e la pubblicazione. Le probabilità congelate, le metriche e le soglie non sono state modificate."
)

h1("2. Procedura di verifica remota")
p("La verifica non è stata eseguita sulla copia di lavoro, ma su ciò che il remoto restituisce:")
bullets([
    "interrogazione dell'API GitHub per visibilità, branch di default e commit;",
    "download dell'archivio del commit dal remoto;",
    "estrazione in una directory pulita, senza .git e senza verification_output/;",
    "uv sync --frozen --python 3.12.16, che risolve esattamente le versioni del lock file;",
    "esecuzione degli entrypoint di verifica sull'estrazione.",
])
code([
    "uv run --frozen python scripts\\verify_delivery.py",
    "uv run --frozen python scripts\\reproduce_evaluation.py",
    "uv run --frozen python scripts\\apply_frozen_models.py",
    "uv run --frozen python scripts\\summarise_results.py",
])
p(
    "Versioni risolte: numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, "
    "statsmodels 0.15.0, scipy 1.18.1, joblib 1.6.0, su Python 3.12.16."
)

h1("3. Esiti")
p("Tutti i controlli sono passati sull'estrazione remota.")
BODY.append(
    table(
        [["Controllo", "Esito", "Dettaglio"],
         ["Inventario della consegna", "passato", "331/331 corrispondenti; 0 mancanti, 0 hash errati, 0 file estranei"],
         ["Prefisso del run manifest", "passato", "5.019 → 6.420 byte, +1.401 byte solo in coda"],
         ["Ricostruzione valutazione (3 soglie)", "passato", "scostamento massimo 5.551e-17 su 16.582 confronti per soglia"],
         ["Applicazione modelli congelati", "passato", "scostamento massimo 2.637e-15 (isotonica), altrimenti ≤ 5.551e-17"],
         ["Rigenerazione snapshot risultati", "passato", "results_summary.csv e h1_decision.json byte-identici"]],
        [2600, 1200, 5200],
    )
)
p(
    "Lo scostamento non nullo nell'applicazione dei modelli non è una differenza sostanziale: "
    "RandomForest.predict_proba non è deterministico al bit tra due chiamate nella stessa sessione "
    "(circa 2.8e-17) e la calibrazione isotonica amplifica localmente questa variazione "
    "(pendenza locale fino a 838). Il risultato è equivalenza numerica entro 1e-12, non identità di file."
)

h1("4. Catena di hash (valori stabili)")
BODY.append(
    table(
        [["Anello", "SHA-256"],
         ["Archivio di consegna originale", "29989ACA386F649C29AF5E69FE6173128116F4D69938A6535BC682187C81C176"],
         ["Freeze manifest", "C19D4600…41E7D8"],
         ["Release record", "6FC68959…231F"],
         ["test_features.csv", "CBBAEE76…ACE9BFE"],
         ["Predizioni congelate (primary / -1,5% / -3%)", "805CB696…9951E5 / D8EFA503…0E0356 / 9F6FCC83…E84412"],
         ["Evaluation run record", "213FE26C…F0D9"],
         ["sp500.xls", "CDF569FF…F58958"],
         ["VIX_History.csv", "89D2C4F6…B2F0B7"]],
        [3000, 6000],
    )
)
p(
    "L'hash del commit finale e lo SHA-256 dell'archivio scaricato dal remoto sono registrati nella "
    "ricevuta di pubblicazione esterna al repository. Non sono inclusi qui per evitare un riferimento "
    "circolare: un file non può contenere l'hash del commit che lo include."
)

h1("5. Cosa la verifica dimostra e cosa non dimostra")
p(
    "Dimostra che, partendo dall'archivio del commit pubblicato e da un ambiente ricostruito dal lock file, "
    "i 331 file consegnati sono quelli dichiarati, i numeri pubblicati si ricostruiscono entro le tolleranze "
    "dichiarate e i modelli salvati producono le probabilità pubblicate senza alcun riaddestramento."
)
p(
    "Non dimostra che ogni chiamata interna al fornitore del modello linguistico sia stata registrata, "
    "né che l'isolamento del filesystem sia stato formalmente provato. Un hash dimostra che un file non è "
    "cambiato dopo il congelamento; non dimostra che gli esiti del test non siano mai stati visti."
)

h1("6. Limiti residui")
bullets([
    "La verifica è stata eseguita su Windows con uv; altri sistemi sono ammessi dal lock file ma non sono l'ambiente congelato.",
    "Le probabilità riapplicate sono equivalenti entro 1e-12, non identiche al bit.",
    "L'hash del commit e dell'archivio remoto vivono solo nella ricevuta esterna.",
    "Il pacchetto non contiene gli esiti del test come input dell'analista: la valutazione indipendente resta del ricercatore.",
])

h1("7. Riepilogo dei risultati (invariato)")
quote(
    "Al test primario (1.255 osservazioni, 40 eventi a -2%) Model 3 non supera nessuno dei tre confronti "
    "primari: H1 non è supportata dal criterio pre-specificato. Model 1 supera solo il confronto con la "
    "frequenza fissa. A -1,5% (82 eventi) i miglioramenti puntuali di Model 3 non sono confermati dagli "
    "intervalli bootstrap primari. A -3% (11 eventi) Model 3 è peggiore di tutti e tre i benchmark, con "
    "intervalli interamente negativi."
)
p(
    "Questi esiti riguardano questa procedura, queste soglie e questo campione; non costituiscono una prova "
    "generale che il VIX non contenga informazione, né un'affermazione causale o di redditività."
)

SECT = (
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
    '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" '
    'w:header="709" w:footer="709" w:gutter="0"/></w:sectPr>'
)

DOCUMENT = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    f"<w:body>{''.join(BODY)}{SECT}</w:body></w:document>"
)


def main() -> None:
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/_rels/document.xml.rels", DOC_RELS)
        zf.writestr("word/document.xml", DOCUMENT)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("docProps/core.xml", CORE)
        zf.writestr("docProps/app.xml", APP)
    print(f"written: {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
