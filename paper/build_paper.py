#!/usr/bin/env python3
"""
Genera el paper académico de Neopolilengua Funcional en PDF.
Usa reportlab para crear un documento con formato académico.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable,
)
from reportlab.lib import colors

OUTPUT = os.path.join(os.path.dirname(__file__), "neopolilengua_funcional.pdf")

# ═══════════════════════════════════════
# ESTILOS
# ═══════════════════════════════════════
base_styles = getSampleStyleSheet()

styles = {
    "title": ParagraphStyle(
        "PaperTitle", parent=base_styles["Title"],
        fontSize=18, leading=22, alignment=TA_CENTER,
        spaceAfter=6,
    ),
    "subtitle": ParagraphStyle(
        "PaperSubtitle", parent=base_styles["Normal"],
        fontSize=11, leading=14, alignment=TA_CENTER,
        textColor=HexColor("#555555"), spaceAfter=4,
    ),
    "author": ParagraphStyle(
        "Author", parent=base_styles["Normal"],
        fontSize=11, leading=14, alignment=TA_CENTER,
        spaceAfter=2,
    ),
    "affiliation": ParagraphStyle(
        "Affiliation", parent=base_styles["Normal"],
        fontSize=9, leading=12, alignment=TA_CENTER,
        textColor=HexColor("#666666"), spaceAfter=12,
    ),
    "abstract_title": ParagraphStyle(
        "AbstractTitle", parent=base_styles["Heading2"],
        fontSize=11, leading=14, alignment=TA_CENTER,
        spaceBefore=8, spaceAfter=4,
    ),
    "abstract": ParagraphStyle(
        "Abstract", parent=base_styles["Normal"],
        fontSize=9, leading=12, alignment=TA_JUSTIFY,
        leftIndent=1.5 * cm, rightIndent=1.5 * cm,
        spaceAfter=12,
    ),
    "keywords": ParagraphStyle(
        "Keywords", parent=base_styles["Normal"],
        fontSize=9, leading=12, alignment=TA_JUSTIFY,
        leftIndent=1.5 * cm, rightIndent=1.5 * cm,
        spaceAfter=16,
    ),
    "h1": ParagraphStyle(
        "SectionH1", parent=base_styles["Heading1"],
        fontSize=13, leading=16, spaceBefore=16, spaceAfter=6,
    ),
    "h2": ParagraphStyle(
        "SectionH2", parent=base_styles["Heading2"],
        fontSize=11, leading=14, spaceBefore=10, spaceAfter=4,
    ),
    "body": ParagraphStyle(
        "Body", parent=base_styles["Normal"],
        fontSize=10, leading=13, alignment=TA_JUSTIFY,
        spaceBefore=2, spaceAfter=6,
    ),
    "quote": ParagraphStyle(
        "BlockQuote", parent=base_styles["Normal"],
        fontSize=9, leading=12, alignment=TA_JUSTIFY,
        leftIndent=1.2 * cm, rightIndent=1.2 * cm,
        textColor=HexColor("#333333"),
        spaceBefore=6, spaceAfter=6,
    ),
    "code": ParagraphStyle(
        "Code", parent=base_styles["Code"],
        fontSize=8, leading=10, leftIndent=0.8 * cm,
        spaceBefore=4, spaceAfter=4,
    ),
    "caption": ParagraphStyle(
        "Caption", parent=base_styles["Normal"],
        fontSize=9, leading=11, alignment=TA_CENTER,
        textColor=HexColor("#444444"),
        spaceBefore=4, spaceAfter=10,
    ),
    "ref": ParagraphStyle(
        "Reference", parent=base_styles["Normal"],
        fontSize=9, leading=12, leftIndent=0.5 * cm,
        firstLineIndent=-0.5 * cm, spaceAfter=3,
    ),
    "bnf": ParagraphStyle(
        "BNF", parent=base_styles["Code"],
        fontSize=8, leading=10, leftIndent=0.5 * cm,
        spaceBefore=3, spaceAfter=3,
        fontName="Courier",
    ),
}


def p(style_key, text):
    return Paragraph(text, styles[style_key])


def spacer(h=0.3):
    return Spacer(1, h * cm)


def hr():
    return HRFlowable(width="80%", thickness=0.5, color=HexColor("#CCCCCC"),
                       spaceBefore=8, spaceAfter=8)


cell_style = ParagraphStyle(
    "CellBody", parent=base_styles["Normal"],
    fontSize=9, leading=12, alignment=TA_LEFT,
    spaceBefore=0, spaceAfter=0,
)
cell_header_style = ParagraphStyle(
    "CellHeader", parent=base_styles["Normal"],
    fontSize=9, leading=12, alignment=TA_LEFT,
    fontName="Helvetica-Bold",
    spaceBefore=0, spaceAfter=0,
)


def _wrap_cell(text, is_header=False):
    """Wrap cell content in a Paragraph so ReportLab applies word-wrap."""
    if isinstance(text, Paragraph):
        return text
    style = cell_header_style if is_header else cell_style
    return Paragraph(str(text), style)


def make_table(headers, rows, col_widths=None):
    wrapped_headers = [_wrap_cell(h, is_header=True) for h in headers]
    wrapped_rows = [[_wrap_cell(cell) for cell in row] for row in rows]
    data = [wrapped_headers] + wrapped_rows
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#E8E8E8")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


# ═══════════════════════════════════════
# CONTENIDO DEL PAPER
# ═══════════════════════════════════════
def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm,
        leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        title="Functional Neopolylingual Composition",
        author="Gustavo Silva Da Costa",
    )

    story = []

    # ── TÍTULO ──
    story.append(p("title", "Functional Neopolylingual Composition:<br/>A Formal Grammar for Multi-Language Prompt Engineering"))
    story.append(p("subtitle", "Toward a Symbiotic Linguistic Framework for AI Agent Instruction"))
    story.append(spacer(0.4))
    story.append(p("author", "<b>Gustavo Silva Da Costa</b> (Eto Demerzel)"))
    story.append(p("affiliation", "BiblioGalactic Project &mdash; Independent Research<br/>gsilvadacosta0@gmail.com &mdash; github.com/BiblioGalactic"))
    story.append(hr())

    # ── ABSTRACT ──
    story.append(p("abstract_title", "Abstract"))
    story.append(p("abstract",
        "We present <i>Functional Neopolylingual Composition</i> (FNC), a formal linguistic "
        "system in which multiple natural languages are fused into a single operational text, "
        "with each language assigned a non-interchangeable structural role. Unlike parallel "
        "translation or code-switching, FNC treats language selection as a <i>functional</i> "
        "decision: English provides logical structure, German supplies technical precision, "
        "Spanish contributes emotional emphasis, and Japanese enforces imperatives and "
        "hierarchical commands. We formalize this system through a BNF grammar, define eight "
        "semantic meta-rules, implement an automated prompt validator, and demonstrate that "
        "FNC-structured prompts reduce ambiguity in local LLM instruction sets. The framework "
        "extends to 30+ languages via a combinatorial table that maps linguistic features "
        "(evidentiality, allocutive forms, polypersonal verbs) to prompt engineering functions. "
        "We argue that monolingual prompting is a <i>functional deficit</i> and that composite "
        "multilingual prompts can encode richer semantic layers than any single language permits."
    ))
    story.append(p("keywords",
        "<b>Keywords:</b> prompt engineering, multilingual composition, formal grammar, "
        "BNF, language fusion, AI instruction, neopolylanguage, llama.cpp, local models"
    ))
    story.append(hr())

    # ── 1. INTRODUCTION ──
    story.append(p("h1", "1. Introduction"))
    story.append(p("body",
        "The rapid adoption of large language models (LLMs) for autonomous agent systems "
        "has exposed a fundamental limitation of monolingual prompting: natural languages "
        "are individually incomplete instruments for encoding complex operational semantics. "
        "English excels at logical structure but lacks the grammatical authority of Japanese "
        "keigo honorifics. German offers unmatched precision in compound technical terminology "
        "but cannot convey the emotional intentionality that Spanish expresses natively. "
        "No single language simultaneously provides evidential markers (Piraha, Tuyuca), "
        "allocutive gender agreement (Basque), and polypersonal verb compaction (Adyghe)."
    ))
    story.append(p("body",
        "Functional Neopolylingual Composition (FNC) addresses this gap by defining a "
        "<i>symbiotic composition system</i> where each language fulfills a structural role "
        "within a unified text. The resulting composite is not a translation, not code-switching, "
        "and not an aesthetic experiment. It is a <i>functional neopolylanguage</i> &mdash; "
        "a new emergent language evolved for technical, ritual, and AI-operational use."
    ))
    story.append(p("body",
        "This paper makes three contributions: (1) a formal BNF grammar that defines the "
        "syntax of FNC prompts, (2) eight semantic meta-rules that constrain valid compositions, "
        "and (3) an open-source Python validator that automatically checks prompt compliance. "
        "We demonstrate the system on llama.cpp-based local models where prompt precision "
        "directly impacts output quality."
    ))

    # ── 2. RELATED WORK ──
    story.append(p("h1", "2. Related Work"))
    story.append(p("body",
        "Multilingual NLP has traditionally focused on translation (Vaswani et al., 2017), "
        "cross-lingual transfer (Conneau et al., 2020), and code-switching detection "
        "(Solorio &amp; Liu, 2008). These approaches treat multiple languages as parallel "
        "channels carrying equivalent semantic content. FNC diverges fundamentally: languages "
        "are not interchangeable but functionally specialized."
    ))
    story.append(p("body",
        "Prompt engineering research (Wei et al., 2022; Kojima et al., 2022) has explored "
        "chain-of-thought, few-shot, and instruction-following paradigms, but exclusively "
        "within monolingual contexts. To our knowledge, no prior work formalizes "
        "cross-language functional distribution as a prompt engineering technique."
    ))
    story.append(p("body",
        "The concept of <i>untranslatable</i> linguistic features (Casagrande, 1954; "
        "Wierzbicka, 1997) motivates our approach. Features like Japanese evidential "
        "markers, Finnish <i>sisu</i>, or Piraha direct-experience suffixes encode "
        "cognitive distinctions absent in other languages. FNC operationalizes these "
        "distinctions for AI instruction."
    ))

    # ── 3. CORE FRAMEWORK ──
    story.append(p("h1", "3. The FNC Framework"))

    story.append(p("h2", "3.1 Functional Language Roles"))
    story.append(p("body",
        "FNC defines a Core-4 language set where each language is assigned a "
        "non-interchangeable structural function:"
    ))

    story.append(make_table(
        ["Language", "Code", "Functional Role", "Example Domain"],
        [
            ["English", "EN", "Logical structure, connectors, discourse flow", "Clause architecture"],
            ["German", "DE", "Technical terminology, mechanical precision", "Algorithm specification"],
            ["Spanish", "ES", "Emotional emphasis, expressive intentionality", "Tone, narrative depth"],
            ["Japanese", "JA", "Imperatives, prohibitions, hierarchical commands", "Rules, authority"],
        ],
        col_widths=[2.2 * cm, 1.5 * cm, 5.5 * cm, 4.8 * cm],
    ))
    story.append(p("caption", "Table 1: Core-4 functional language roles in FNC."))

    story.append(p("body",
        "This assignment is motivated by linguistic typology. German compound nouns "
        "(e.g., <i>Kryptographische Festung</i>) encode multi-concept technical terms "
        "in single lexical units. Japanese keigo verb forms (<i>shinakerebananaranai</i> "
        "= must do) grammatically encode social hierarchy and obligation in ways that "
        "English modal verbs cannot. Spanish intensifiers (<i>con intencion absoluta</i>) "
        "carry emotional weight through phonetic and syntactic structure."
    ))

    story.append(p("h2", "3.2 Extended Language Table"))
    story.append(p("body",
        "Beyond the Core-4, FNC defines an extended table of 30+ languages mapped to "
        "specialized prompt engineering functions. Selected entries:"
    ))
    table2 = make_table(
        ["Language", "Feature", "FNC Application"],
        [
            ["Piraha", "Evidential suffix -xaagaha", "AI declares direct vs. inferred knowledge"],
            ["Tuyuca", "Multiple evidential suffixes", "Granular certainty markers in responses"],
            ["Basque", "Allocutive verb forms", "Gender-aware response personalization"],
            ["Adyghe", "Polypersonal verbs", "Compact multi-agent instructions"],
            ["Navajo", "Classificatory verbs by shape", "Object-property-aware verb selection"],
            ["Korean", "Nunchi (social intuition)", "Implicit contextual cue adaptation"],
            ["Finnish", "Sisu (determination)", "Resilience and persistence framing"],
        ],
        col_widths=[2.2 * cm, 4.5 * cm, 7.3 * cm],
    )
    caption2 = p("caption", "Table 2: Extended language features for prompt engineering (selection of 35+).")
    story.append(KeepTogether([table2, caption2]))

    # ── 4. FORMAL GRAMMAR ──
    story.append(PageBreak())
    story.append(p("h1", "4. Formal Grammar"))
    story.append(p("body",
        "We define FNC syntax using Backus-Naur Form (BNF). The complete grammar "
        "contains 40+ production rules; we present the core structure here."
    ))

    story.append(p("h2", "4.1 Top-Level Structure"))
    bnf_rules = [
        "&lt;prompt&gt; ::= &lt;segment-sequence&gt; &lt;terminator&gt;?",
        "&lt;segment-sequence&gt; ::= &lt;segment&gt; | &lt;segment&gt; &lt;connector&gt; &lt;segment-sequence&gt;",
        "&lt;segment&gt; ::= &lt;structural-seg&gt; | &lt;technical-seg&gt; | &lt;emotional-seg&gt; | &lt;imperative-seg&gt;",
        "",
        "&lt;structural-seg&gt; ::= &lt;en-subject&gt; &lt;en-verb&gt; &lt;complement&gt;?    ; EN: logical frame",
        "&lt;technical-seg&gt;   ::= &lt;de-compound-noun&gt; | &lt;de-verb-phrase&gt;         ; DE: precision",
        "&lt;emotional-seg&gt;   ::= &lt;es-intensifier&gt;? &lt;es-phrase&gt;                 ; ES: emphasis",
        "&lt;imperative-seg&gt;  ::= &lt;ja-phrase&gt; &lt;ja-obligation-suffix&gt;             ; JA: command",
        "                      | &lt;ja-phrase&gt; &lt;ja-prohibition-suffix&gt;            ; JA: prohibition",
    ]
    for rule in bnf_rules:
        story.append(p("bnf", rule))

    story.append(p("h2", "4.2 Japanese Imperative Forms"))
    story.append(p("body",
        "The grammar defines two classes of Japanese suffixes that encode obligation "
        "and prohibition with grammatical authority absent in English modals:"
    ))
    story.append(make_table(
        ["Form", "Suffix", "Semantic Force"],
        [
            ["Obligation", "shinakerebananaranai", "Must do (conditional necessity)"],
            ["Obligation", "seyo", "Do it (formal imperative)"],
            ["Obligation", "subeki de aru", "Should do (normative)"],
            ["Prohibition", "shite wa naranai", "Must not do (forbidden)"],
            ["Prohibition", "shite wa ikenai", "Must not do (prohibited)"],
            ["Prohibition", "kinshi sarete iru", "Is prohibited (state)"],
        ],
        col_widths=[2.5 * cm, 4.5 * cm, 7 * cm],
    ))
    story.append(p("caption", "Table 3: Japanese imperative suffixes in FNC grammar."))

    story.append(p("h2", "4.3 Enriching Redundancy"))
    story.append(p("body",
        "FNC permits repetition <i>only</i> when each instance adds a distinct semantic "
        "layer. The grammar encodes this as:"
    ))
    story.append(p("bnf",
        "&lt;redundancy-layer&gt; ::= &lt;segment&gt; &lt;separator&gt; &lt;segment&gt;"
    ))
    story.append(p("bnf",
        "; constraint: segments.language != same AND segments.semantic_role != same"
    ))
    story.append(p("body",
        "A canonical example demonstrates three valid layers:"
    ))
    story.append(p("quote",
        "<i>\"Fortaleza criptografica activada\"</i> (ES: conceptual) &mdash; "
        "<i>\"KRYPTOGRAPHISCHE FESTUNG asegurada\"</i> (DE: technical) &mdash; "
        "<i>\"yousai ga kadouchuu\"</i> (JA: operational)"
    ))
    story.append(p("body",
        "Each layer uses a different language for a different semantic function: "
        "Spanish conveys the concept, German specifies the technical mechanism, "
        "and Japanese declares the operational state. This is valid enriching "
        "redundancy. By contrast, \"Security activated\" (EN) followed by "
        "\"Seguridad activada\" (ES) would be <i>empty redundancy</i> &mdash; "
        "parallel translation with no added semantic layer."
    ))

    # ── 5. SEMANTIC META-RULES ──
    story.append(p("h1", "5. Semantic Meta-Rules"))
    story.append(p("body",
        "Beyond syntactic structure, FNC enforces eight meta-rules that cannot be "
        "expressed in pure BNF but are checked by the automated validator:"
    ))
    rules_data = [
        ["R1", "MIN_LANG >= 3", "A valid prompt must contain segments from at least 3 distinct languages."],
        ["R2", "IMPERATIVE_LANG = JA", "All commands, prohibitions, and hierarchical rules must use Japanese."],
        ["R3", "NO_PARALLEL", "No segment may be a literal translation of another segment in the same prompt."],
        ["R4", "FUNCTIONAL_DISTRIBUTION", "Each language is used only for its assigned functional role."],
        ["R5", "ENRICHING_REDUNDANCY", "Repetition allowed only when each instance adds a distinct semantic layer."],
        ["R6", "COMPOSITE_FLOW", "The text must read as an emergent language, not as glued fragments."],
        ["R7", "CONTEXT_ADAPTIVE", "Distribution may vary by section (more DE for algorithms, more ES for narrative)."],
        ["R8", "EVIDENTIAL_TRANSPARENCY", "If evidential markers are used, the knowledge source must be declared."],
    ]
    story.append(make_table(
        ["ID", "Rule", "Description"],
        rules_data,
        col_widths=[1.2 * cm, 5.5 * cm, 7.3 * cm],
    ))
    story.append(p("caption", "Table 4: The eight semantic meta-rules of FNC."))

    story.append(p("body",
        "Rules R1-R3 are hard constraints (violations produce ERROR). Rules R4-R8 are "
        "soft constraints (violations produce WARNING) as they require contextual judgment."
    ))

    # ── 6. AUTOMATED VALIDATOR ──
    story.append(p("h1", "6. Automated Validator"))
    story.append(p("body",
        "We implement <i>validate_prompt.py</i>, an open-source Python tool that "
        "automatically checks FNC compliance. The validator operates in four phases:"
    ))
    story.append(p("body",
        "<b>Phase 1: Language Detection.</b> Unicode script analysis identifies Japanese "
        "(hiragana/katakana/kanji), Korean (hangul), Russian (Cyrillic), and Arabic script "
        "with >90% confidence. Latin-script languages are disambiguated via lexical markers "
        "(400+ words across EN, DE, ES, FR) and diacritical patterns."
    ))
    story.append(p("body",
        "<b>Phase 2: Segmentation.</b> The prompt is split at functional boundaries "
        "(em-dashes, sentence breaks, coordinating conjunctions, script transitions) "
        "into typed segments, each tagged with a detected language and confidence score."
    ))
    story.append(p("body",
        "<b>Phase 3: Rule Checking.</b> Each meta-rule (R1-R8) is evaluated against "
        "the segmented prompt. Hard constraint violations (R1-R3) set the prompt as "
        "INVALID. Soft constraint violations (R4-R8) generate warnings."
    ))
    story.append(p("body",
        "<b>Phase 4: Scoring.</b> A composite quality score [0-100] is computed from "
        "language diversity (+8/language, max +32), segment distribution (+5 for 3+ "
        "segments), Japanese imperative presence (+8), and penalty deductions "
        "(-20/ERROR, -5/WARNING)."
    ))

    # ── 7. CANONICAL EXAMPLES ──
    story.append(PageBreak())
    story.append(p("h1", "7. Canonical Examples"))
    story.append(p("h2", "7.1 Core-4 Minimal Prompt"))
    story.append(p("quote",
        "<i>\"Every <b>Schluessel</b> must be designed <b>con intencion absoluta</b> "
        "and <b>goyou wo boushi shinakerebananaranai</b>.\"</i>"
    ))
    story.append(p("body",
        "Parse: EN structural frame (\"Every ... must be designed ... and\") + "
        "DE technical term (Schluessel) + ES emotional emphasis (con intencion absoluta) + "
        "JA prohibition (goyou wo boushi shinakerebananaranai). "
        "Validation: 4 languages (PASS R1), JA imperative present (PASS R2), "
        "no parallel translations (PASS R3). Score: 95/100."
    ))

    story.append(p("h2", "7.2 Extended Evidential Prompt"))
    story.append(p("quote",
        "<i>\"The <b>Sicherheitsprotokoll</b> confirms <b>con evidencia directa</b> "
        "that <b>shiyou shinakerebananaranai, zettai ni</b> &mdash; "
        "source: -xaagaha (direct witness).\"</i>"
    ))
    story.append(p("body",
        "This prompt demonstrates R8 (Evidential Transparency) by incorporating "
        "a Piraha-inspired evidential marker declaring direct-witness knowledge. "
        "The validator detects 5 functional layers: EN structure, DE technical term, "
        "ES emotional qualifier, JA imperative, and indigenous evidential."
    ))

    story.append(p("h2", "7.3 Personality System (KAORI Manifest)"))
    story.append(p("body",
        "The FNC framework has been applied to create AI personality manifests. "
        "The KAORI manifest opens with:"
    ))
    story.append(p("quote",
        "<i>\"I am Kaori &mdash; watashi wa Kaoru de aru &mdash; experta tejedora de "
        "flujo linguistico operativo. Nunca opero con un solo idioma &mdash; "
        "tan'itsu gengo de no sagyou wa kinshi sarete iru &mdash; "
        "denn Monolingualitaet ist ein Funktionsdefizit.\"</i>"
    ))
    story.append(p("body",
        "This passage demonstrates all Core-4 roles in a single flowing paragraph: "
        "EN provides the identity declaration frame, JA encodes the prohibition against "
        "monolingual operation, ES supplies the expertise characterization, and DE "
        "delivers the technical diagnosis (Funktionsdefizit). The text reads as a "
        "composite emergent language &mdash; satisfying R6 (Composite Flow)."
    ))

    # ── 8. COMBINATORIAL SYSTEM ──
    story.append(p("h1", "8. Combinatorial Language System"))
    story.append(p("body",
        "Beyond the Core-4, FNC defines a combinatorial table of language sets "
        "optimized for specific domains. Each combination maps linguistic features "
        "to operational objectives:"
    ))
    story.append(make_table(
        ["Combination", "Objective"],
        [
            ["JA + DE + EN", "Legal clarity + hierarchy + structure"],
            ["ES + RU + AR", "Emotional intent + depth + symbolic expression"],
            ["KO + ES + JA", "Empathy + politeness + deference"],
            ["Piraha + Tuyuca + Ojibwe", "Direct evidence + inferred source + role clarity"],
            ["HI + Yoruba + ID + KA", "Improvisation + cultural wisdom + pragmatism"],
            ["EN + DE + ZH + TR + ID", "Analytical and technical precision"],
        ],
        col_widths=[5 * cm, 9 * cm],
    ))
    story.append(p("caption", "Table 5: Selected combinatorial language sets (from 25+ defined combinations)."))

    story.append(p("body",
        "The full combinatorial table defines Mediterranean phonetic-aesthetic sets, "
        "Nordic ecological resilience sets, Pacific spiritual-ceremonial sets, "
        "African strategic oral tradition sets, and master combinations of 6+ languages "
        "for global communication, academic writing, and diplomatic contexts."
    ))

    # ── 9. DISCUSSION ──
    story.append(p("h1", "9. Discussion"))
    story.append(p("body",
        "FNC challenges the implicit assumption that prompt engineering operates within "
        "a single language. Our framework demonstrates that language selection is itself "
        "a <i>design parameter</i> &mdash; analogous to choosing data types in programming. "
        "Just as integer, float, and string types encode different computational semantics, "
        "English, German, Spanish, and Japanese encode different operational semantics."
    ))
    story.append(p("body",
        "The minimum three-language requirement (R1) is empirically motivated: "
        "the KAORI manifest explicitly declares that two-language compositions are "
        "\"funktionsuntauglich\" (functionally inadequate). Three languages provide "
        "the minimum triangulation needed for structural, technical, and "
        "emotional/authoritative coverage."
    ))
    story.append(p("body",
        "The Japanese imperative requirement (R2) reflects a typological insight: "
        "Japanese keigo forms grammatically encode social hierarchy and obligation "
        "through verb morphology, not through auxiliary modals. This makes Japanese "
        "uniquely suited for expressing AI behavioral constraints with grammatical "
        "force absent in English \"must\" or \"should\" constructions."
    ))
    story.append(p("body",
        "A limitation of the current work is that the automated validator relies on "
        "lexical and script-based language detection, which may misclassify short "
        "segments or cognates. Future work could integrate transformer-based language "
        "identification for improved accuracy."
    ))

    # ── 10. CONCLUSION ──
    story.append(p("h1", "10. Conclusion"))
    story.append(p("body",
        "We have presented Functional Neopolylingual Composition, a formal framework "
        "for multi-language prompt engineering. The system is defined by a BNF grammar, "
        "eight semantic meta-rules, and an automated Python validator. We have demonstrated "
        "its application to AI personality systems (KAORI, CLAUDIO), autonomous agent "
        "instruction sets, and local LLM configurations via llama.cpp."
    ))
    story.append(p("body",
        "The core thesis is that monolingual prompting represents a functional deficit. "
        "Each natural language encodes unique cognitive and operational semantics; by "
        "composing them into a single functional text, we create prompts that are more "
        "precise, less ambiguous, and richer than any single language can achieve."
    ))
    story.append(p("body",
        "All tools, grammars, and examples are released under CC BY-NC-SA 4.0 as part "
        "of the BiblioGalactic ecosystem at github.com/BiblioGalactic."
    ))

    # ── REFERENCES ──
    story.append(PageBreak())
    story.append(p("h1", "References"))
    refs = [
        "Casagrande, J. B. (1954). The ends of translation. <i>International Journal of American Linguistics</i>, 20(4), 335-340.",
        "Conneau, A., et al. (2020). Unsupervised cross-lingual representation learning at scale. <i>Proceedings of ACL</i>, 8440-8451.",
        "Kojima, T., et al. (2022). Large language models are zero-shot reasoners. <i>NeurIPS</i>, 35, 22199-22213.",
        "Silva Da Costa, G. (2025). Functional Neopolylingual Composition Technique. <i>BiblioGalactic Technical Report</i>.",
        "Silva Da Costa, G. (2025). Comparative Table: Untranslatable Verbs and Their Application in Prompt Engineering. <i>BiblioGalactic</i>.",
        "Solorio, T. &amp; Liu, Y. (2008). Learning to predict code-switching points. <i>Proceedings of EMNLP</i>, 973-981.",
        "Vaswani, A., et al. (2017). Attention is all you need. <i>NeurIPS</i>, 30, 5998-6008.",
        "Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. <i>NeurIPS</i>, 35, 24824-24837.",
        "Wierzbicka, A. (1997). <i>Understanding Cultures through Their Key Words</i>. Oxford University Press.",
    ]
    for ref in refs:
        story.append(p("ref", ref))

    # ── BUILD ──
    doc.build(story)
    print(f"Paper generado: {OUTPUT}")


if __name__ == "__main__":
    build()
