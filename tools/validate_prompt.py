#!/usr/bin/env python3
# ============================================================
# NEOPOLILENGUA FUNCIONAL — Validador de Prompts
# ============================================================
# Verifica que un prompt cumple las reglas formales de la
# gramática funcional neopolilingüe.
#
# Autor: Eto Demerzel (Gustavo Silva Da Costa)
# Versión: 1.0.0
# Licencia: CC BY-NC-SA 4.0
#
# Uso:
#   python3 validate_prompt.py "Every Schlüssel must be..."
#   python3 validate_prompt.py --file prompt.txt
#   python3 validate_prompt.py --interactive
#   echo "prompt" | python3 validate_prompt.py --stdin
# ============================================================

import re
import sys
import json
import unicodedata
import argparse
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


# ═══════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════

MIN_LANGUAGES = 3
CORE_LANGUAGES = {"EN", "DE", "ES", "JA"}
EXTENDED_LANGUAGES = {
    "FR", "RU", "AR", "KO", "ZH", "FI", "EU", "QU",
    "PT", "IT", "TR", "HI", "NL", "DA", "SV", "PL"
}
ALL_LANGUAGES = CORE_LANGUAGES | EXTENDED_LANGUAGES


class Lang(Enum):
    """Idiomas soportados con su rol funcional."""
    EN = "structural"       # Estructura lógica, conectores
    DE = "technical"        # Terminología técnica, precisión
    ES = "emotional"        # Carga emocional, expresividad
    JA = "imperative"       # Imperativos, prohibiciones, jerarquía
    FR = "diplomatic"       # Diplomacia, refinamiento
    RU = "depth"            # Profundidad, introspección
    AR = "solemn"           # Solemnidad, ética
    KO = "sensitivity"      # Sensibilidad social
    ZH = "density"          # Densidad ideográfica
    FI = "resilience"       # Resiliencia, determinación
    EU = "neutrality"       # Neutralidad estructural
    QU = "ecological"       # Ecología, colectividad
    PT = "warmth"           # Calidez, nostalgia
    IT = "melody"           # Melodía verbal
    TR = "modular"          # Modularidad sintáctica
    HI = "ingenuity"        # Ingenio, adaptabilidad
    UNKNOWN = "unknown"


class Severity(Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class ValidationIssue:
    rule: str
    severity: Severity
    message: str
    position: Optional[int] = None
    suggestion: Optional[str] = None


@dataclass
class SegmentAnalysis:
    text: str
    language: Lang
    role: str
    start: int
    end: int
    confidence: float = 1.0


@dataclass
class ValidationResult:
    valid: bool
    prompt: str
    segments: list = field(default_factory=list)
    languages_detected: set = field(default_factory=set)
    issues: list = field(default_factory=list)
    score: float = 0.0

    def to_dict(self):
        return {
            "valid": self.valid,
            "score": round(self.score, 2),
            "languages": sorted(self.languages_detected),
            "language_count": len(self.languages_detected),
            "segments": [
                {
                    "text": s.text,
                    "language": s.language.name,
                    "role": s.role,
                    "confidence": round(s.confidence, 2),
                }
                for s in self.segments
            ],
            "issues": [
                {
                    "rule": i.rule,
                    "severity": i.severity.value,
                    "message": i.message,
                    "suggestion": i.suggestion,
                }
                for i in self.issues
            ],
        }


# ═══════════════════════════════════════════════════════
# DETECCIÓN DE IDIOMAS
# ═══════════════════════════════════════════════════════

# Patrones Unicode por script
_HIRAGANA = re.compile(r"[\u3040-\u309F]")
_KATAKANA = re.compile(r"[\u30A0-\u30FF]")
_KANJI = re.compile(r"[\u4E00-\u9FFF]")
_HANGUL = re.compile(r"[\uAC00-\uD7AF\u1100-\u11FF]")
_CYRILLIC = re.compile(r"[\u0400-\u04FF]")
_ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F]")
_DEVANAGARI = re.compile(r"[\u0900-\u097F]")

# Marcadores léxicos por idioma
_DE_MARKERS = {
    "müssen", "sollen", "können", "dürfen", "werden", "sein",
    "und", "oder", "nicht", "kein", "keine", "durch", "jeder",
    "jede", "jedes", "alle", "nur", "ohne", "für", "ist",
    "Schlüssel", "Festung", "Sicherheit", "Funktion",
    "Struktur", "Fluss", "Protokoll", "Modul", "Einheit",
}

_ES_MARKERS = {
    "con", "sin", "del", "los", "las", "una", "cada", "todo",
    "toda", "para", "pero", "como", "más", "muy", "también",
    "siempre", "nunca", "absoluta", "función", "intención",
    "criptosegura", "excepción", "alguna", "ninguna",
    "activada", "asegurada", "operativo", "continuar",
}

_EN_MARKERS = {
    "the", "and", "but", "or", "every", "each", "all", "must",
    "be", "is", "are", "was", "were", "not", "no", "has",
    "have", "will", "should", "can", "may", "designed",
    "required", "system", "function", "operation", "where",
    "when", "however", "therefore", "thus",
}

_FR_MARKERS = {
    "le", "la", "les", "des", "une", "est", "sont", "avec",
    "sans", "pour", "dans", "sur", "par", "continuez",
    "précision", "élégance", "diplomatique",
}

# Sufijos japoneses de obligación/prohibición
_JA_OBLIGATION = [
    "しなければならない", "せよ", "すべきである", "べし",
    "なければならない", "ねばならない",
]
_JA_PROHIBITION = [
    "してはならない", "してはいけない", "禁止されている",
    "排除されるべきである", "許されない", "禁ず",
]
_JA_IMPERATIVE_PATTERNS = _JA_OBLIGATION + _JA_PROHIBITION


def _has_cjk(text: str) -> bool:
    return bool(_KANJI.search(text) or _HIRAGANA.search(text) or _KATAKANA.search(text))


def _has_hangul(text: str) -> bool:
    return bool(_HANGUL.search(text))


def _has_cyrillic(text: str) -> bool:
    return bool(_CYRILLIC.search(text))


def _has_arabic(text: str) -> bool:
    return bool(_ARABIC.search(text))


def _has_devanagari(text: str) -> bool:
    return bool(_DEVANAGARI.search(text))


def _count_markers(words: set, markers: set) -> int:
    return len(words & markers)


def detect_language(text: str) -> tuple:
    """Detecta el idioma de un fragmento de texto.

    Returns:
        (Lang, float): idioma detectado y confianza [0.0-1.0]
    """
    text_stripped = text.strip()
    if not text_stripped:
        return Lang.UNKNOWN, 0.0

    # Detección por script Unicode (alta confianza)
    if _has_cjk(text_stripped):
        # Distinguir JA de ZH
        if _HIRAGANA.search(text_stripped) or _KATAKANA.search(text_stripped):
            return Lang.JA, 0.95
        return Lang.ZH, 0.80

    if _has_hangul(text_stripped):
        return Lang.KO, 0.95

    if _has_cyrillic(text_stripped):
        return Lang.RU, 0.90

    if _has_arabic(text_stripped):
        return Lang.AR, 0.90

    if _has_devanagari(text_stripped):
        return Lang.HI, 0.90

    # Detección léxica para idiomas latinos
    words_lower = set(re.findall(r"[a-záéíóúñäöüßàèùâêîôûçæøå]+",
                                  text_stripped.lower()))

    de_score = _count_markers(words_lower, {m.lower() for m in _DE_MARKERS})
    es_score = _count_markers(words_lower, {m.lower() for m in _ES_MARKERS})
    en_score = _count_markers(words_lower, {m.lower() for m in _EN_MARKERS})
    fr_score = _count_markers(words_lower, {m.lower() for m in _FR_MARKERS})

    # Detectar por caracteres especiales del alemán
    if re.search(r"[ÄÖÜäöüß]", text_stripped):
        de_score += 3

    # Detectar por caracteres especiales del español
    if re.search(r"[áéíóúñ¿¡]", text_stripped):
        es_score += 2

    # Detectar por caracteres del francés
    if re.search(r"[àèùâêîôûçæ]", text_stripped):
        fr_score += 2

    scores = {"EN": en_score, "DE": de_score, "ES": es_score, "FR": fr_score}
    best = max(scores, key=scores.get)
    best_score = scores[best]
    total = sum(scores.values()) or 1

    if best_score == 0:
        return Lang.UNKNOWN, 0.0

    confidence = min(best_score / total, 0.95)
    lang_map = {"EN": Lang.EN, "DE": Lang.DE, "ES": Lang.ES, "FR": Lang.FR}
    return lang_map[best], confidence


# ═══════════════════════════════════════════════════════
# SEGMENTACIÓN
# ═══════════════════════════════════════════════════════

def _detect_word_language(word: str) -> Lang:
    """Detecta idioma de una sola palabra."""
    if _has_cjk(word):
        return Lang.JA if (_HIRAGANA.search(word) or _KATAKANA.search(word)) else Lang.ZH
    if _has_hangul(word):
        return Lang.KO
    if _has_cyrillic(word):
        return Lang.RU
    if _has_arabic(word):
        return Lang.AR
    if _has_devanagari(word):
        return Lang.HI

    w = word.lower().strip(".,;:!?\"'()-")
    if not w:
        return Lang.UNKNOWN

    if w in {m.lower() for m in _DE_MARKERS} or re.search(r"[ÄÖÜäöüß]", word):
        return Lang.DE
    if w in {m.lower() for m in _ES_MARKERS} or re.search(r"[áéíóúñ¿¡]", word):
        return Lang.ES
    if w in {m.lower() for m in _EN_MARKERS}:
        return Lang.EN
    if w in {m.lower() for m in _FR_MARKERS} or re.search(r"[àèùâêîôûç]", word):
        return Lang.FR

    return Lang.UNKNOWN


def segment_prompt(text: str) -> list:
    """Segmenta un prompt en fragmentos por idioma detectado.

    Usa análisis word-by-word para detectar transiciones de idioma
    y agrupa palabras consecutivas del mismo idioma.
    """
    segments = []

    # Primero: separar por delimitadores explícitos (—, –)
    macro_parts = re.split(r"(\s*[–—]\s*)", text)

    global_pos = 0
    for macro in macro_parts:
        stripped = macro.strip()
        if not stripped or stripped in {"–", "—"}:
            global_pos += len(macro)
            continue

        # Dentro de cada macro-parte: análisis word-by-word
        # Separar texto CJK de texto latino
        tokens = re.findall(r"[\u3040-\u9FFF\uAC00-\uD7AF]+|[^\s\u3040-\u9FFF\uAC00-\uD7AF]+", stripped)

        current_lang = Lang.UNKNOWN
        current_words = []
        current_start = global_pos

        for token in tokens:
            token_clean = token.strip()
            if not token_clean:
                continue

            lang = _detect_word_language(token_clean)

            # Si es UNKNOWN, hereda el idioma actual
            if lang == Lang.UNKNOWN:
                current_words.append(token_clean)
                continue

            # Si cambia el idioma, guardar segmento anterior
            if lang != current_lang and current_lang != Lang.UNKNOWN and current_words:
                seg_text = " ".join(current_words)
                full_lang, confidence = detect_language(seg_text)
                if full_lang == Lang.UNKNOWN:
                    full_lang = current_lang
                    confidence = 0.7
                segments.append(SegmentAnalysis(
                    text=seg_text,
                    language=full_lang,
                    role=full_lang.value,
                    start=current_start,
                    end=current_start + len(seg_text),
                    confidence=confidence,
                ))
                current_words = []
                current_start = global_pos

            current_lang = lang
            current_words.append(token_clean)

        # Guardar último segmento
        if current_words:
            seg_text = " ".join(current_words)
            full_lang, confidence = detect_language(seg_text)
            if full_lang == Lang.UNKNOWN:
                full_lang = current_lang
                confidence = 0.7
            segments.append(SegmentAnalysis(
                text=seg_text,
                language=full_lang,
                role=full_lang.value,
                start=current_start,
                end=current_start + len(seg_text),
                confidence=confidence,
            ))

        global_pos += len(macro)

    return segments


# ═══════════════════════════════════════════════════════
# VALIDACIÓN DE REGLAS
# ═══════════════════════════════════════════════════════

def _check_min_languages(result: ValidationResult):
    """R1: Mínimo 3 idiomas distintos."""
    count = len(result.languages_detected - {"UNKNOWN"})
    if count < MIN_LANGUAGES:
        result.issues.append(ValidationIssue(
            rule="R1:MIN_LANG",
            severity=Severity.ERROR,
            message=f"Solo {count} idioma(s) detectado(s). Mínimo requerido: {MIN_LANGUAGES}.",
            suggestion=f"Añadir segmentos en {MIN_LANGUAGES - count} idioma(s) adicional(es). "
                       f"Detectados: {sorted(result.languages_detected - {'UNKNOWN'})}",
        ))
        result.valid = False


def _check_imperative_language(result: ValidationResult):
    """R2: Imperativos y prohibiciones DEBEN ser en japonés."""
    imperative_patterns_latin = [
        r"\bmust\b", r"\bshall\b", r"\bprohibited\b",
        r"\bforbidden\b", r"\bnever\b.*\ballow",
        r"\bdebe\b", r"\bprohibido\b", r"\bforbidden\b",
        r"\bnunca\b.*\bpermit", r"\bverboten\b",
    ]

    for seg in result.segments:
        if seg.language == Lang.JA:
            continue

        text_lower = seg.text.lower()
        for pattern in imperative_patterns_latin:
            if re.search(pattern, text_lower):
                # Verificar si hay un segmento JA cercano que lo refuerce
                has_ja_reinforcement = any(
                    s.language == Lang.JA for s in result.segments
                )
                if not has_ja_reinforcement:
                    result.issues.append(ValidationIssue(
                        rule="R2:IMPERATIVE_JA",
                        severity=Severity.WARNING,
                        message=f"Imperativo/prohibición detectado en {seg.language.name}: "
                                f"'{seg.text[:50]}...'",
                        suggestion="Los imperativos deben expresarse en japonés (JA). "
                                   "Ejemplo: しなければならない (obligación) o "
                                   "してはならない (prohibición).",
                    ))
                break


def _check_parallel_translation(result: ValidationResult):
    """R3: Sin traducciones paralelas."""
    # Heurística: detectar segmentos con misma longitud ±20% y mismo rol
    seen_roles = {}
    for seg in result.segments:
        if seg.role == "unknown":
            continue
        key = seg.role
        if key in seen_roles:
            prev = seen_roles[key]
            len_ratio = len(seg.text) / max(len(prev.text), 1)
            if 0.7 <= len_ratio <= 1.3 and seg.language == prev.language:
                result.issues.append(ValidationIssue(
                    rule="R3:NO_PARALLEL",
                    severity=Severity.WARNING,
                    message=f"Posible traducción paralela: '{prev.text[:30]}...' "
                            f"y '{seg.text[:30]}...' ({seg.language.name})",
                    suggestion="Cada segmento debe aportar una función semántica "
                               "distinta. Fusionar o redistribuir roles.",
                ))
        seen_roles[key] = seg


def _check_functional_distribution(result: ValidationResult):
    """R4: Cada idioma cumple su rol asignado."""
    role_violations = []
    for seg in result.segments:
        if seg.language in {Lang.UNKNOWN}:
            continue
        expected_role = seg.language.value
        # En la práctica, los roles se mezclan en segmentos híbridos
        # Solo alertar si un idioma core se usa mayoritariamente fuera de rol
        if seg.language in {Lang.EN, Lang.DE, Lang.ES, Lang.JA}:
            if seg.confidence > 0.8:
                role_violations.append((seg.language.name, expected_role, seg.text[:40]))

    # Info (no error): distribución funcional detectada
    if role_violations:
        roles_used = {seg.language.name: seg.language.value
                      for seg in result.segments if seg.language != Lang.UNKNOWN}
        result.issues.append(ValidationIssue(
            rule="R4:DISTRIBUTION",
            severity=Severity.INFO,
            message=f"Distribución funcional: {roles_used}",
        ))


def _check_composite_flow(result: ValidationResult):
    """R6: El texto debe fluir como idioma emergente."""
    if len(result.segments) < 2:
        result.issues.append(ValidationIssue(
            rule="R6:COMPOSITE_FLOW",
            severity=Severity.WARNING,
            message="Solo 1 segmento detectado. La composición requiere fusión multi-segmento.",
            suggestion="Integrar al menos 2-3 segmentos de idiomas distintos en flujo natural.",
        ))

    # Verificar que no hay bloques aislados (todo un párrafo en un solo idioma)
    consecutive_same = 0
    prev_lang = None
    for seg in result.segments:
        if seg.language == prev_lang and seg.language != Lang.UNKNOWN:
            consecutive_same += 1
        else:
            consecutive_same = 0
        prev_lang = seg.language

    if consecutive_same >= 3:
        result.issues.append(ValidationIssue(
            rule="R6:COMPOSITE_FLOW",
            severity=Severity.WARNING,
            message="3+ segmentos consecutivos en el mismo idioma. "
                    "El flujo compuesto requiere alternancia.",
            suggestion="Intercalar segmentos de otros idiomas para mantener "
                       "el efecto de idioma emergente.",
        ))


def _check_ja_imperative_forms(result: ValidationResult):
    """Verificar que segmentos JA usen formas imperativas correctas."""
    for seg in result.segments:
        if seg.language != Lang.JA:
            continue
        has_imperative = any(
            pattern in seg.text for pattern in _JA_IMPERATIVE_PATTERNS
        )
        if has_imperative:
            result.issues.append(ValidationIssue(
                rule="R2:JA_FORM",
                severity=Severity.INFO,
                message=f"Forma imperativa JA detectada: '{seg.text[:60]}'",
            ))


def _calculate_score(result: ValidationResult) -> float:
    """Calcula puntuación de calidad [0.0-100.0]."""
    score = 50.0  # Base

    # Bonus por número de idiomas
    lang_count = len(result.languages_detected - {"UNKNOWN"})
    score += min(lang_count * 8, 32)  # Hasta +32 por 4 idiomas

    # Bonus por segmentos bien distribuidos
    if len(result.segments) >= 3:
        score += 5
    if len(result.segments) >= 5:
        score += 5

    # Bonus por JA imperativo presente
    has_ja_imperative = any(
        s.language == Lang.JA and any(p in s.text for p in _JA_IMPERATIVE_PATTERNS)
        for s in result.segments
    )
    if has_ja_imperative:
        score += 8

    # Penalización por issues
    for issue in result.issues:
        if issue.severity == Severity.ERROR:
            score -= 20
        elif issue.severity == Severity.WARNING:
            score -= 5

    return max(0.0, min(100.0, score))


# ═══════════════════════════════════════════════════════
# VALIDADOR PRINCIPAL
# ═══════════════════════════════════════════════════════

def validate(prompt: str) -> ValidationResult:
    """Valida un prompt contra las reglas de Neopolilengua Funcional.

    Args:
        prompt: Texto a validar.

    Returns:
        ValidationResult con análisis completo.
    """
    result = ValidationResult(
        valid=True,
        prompt=prompt,
    )

    # Segmentar
    result.segments = segment_prompt(prompt)

    # Recopilar idiomas
    result.languages_detected = {
        seg.language.name for seg in result.segments
        if seg.language != Lang.UNKNOWN
    }

    # Ejecutar checks
    _check_min_languages(result)
    _check_imperative_language(result)
    _check_parallel_translation(result)
    _check_functional_distribution(result)
    _check_composite_flow(result)
    _check_ja_imperative_forms(result)

    # Calcular score
    result.score = _calculate_score(result)

    return result


# ═══════════════════════════════════════════════════════
# FORMATEADOR DE SALIDA
# ═══════════════════════════════════════════════════════

_COLORS = {
    "reset": "\033[0m",
    "red": "\033[0;31m",
    "green": "\033[0;32m",
    "yellow": "\033[1;33m",
    "cyan": "\033[0;36m",
    "bold": "\033[1m",
    "dim": "\033[2m",
}


def format_result(result: ValidationResult, color: bool = True) -> str:
    """Formatea el resultado para terminal."""
    c = _COLORS if color else {k: "" for k in _COLORS}
    lines = []

    lines.append(f"\n{c['bold']}═══ NEOPOLILENGUA FUNCIONAL — Validación ═══{c['reset']}")
    lines.append(f"{c['dim']}Prompt: {result.prompt[:80]}{'...' if len(result.prompt) > 80 else ''}{c['reset']}")
    lines.append("")

    # Segmentos
    lines.append(f"{c['cyan']}▸ Segmentos detectados:{c['reset']}")
    for seg in result.segments:
        conf = f"{seg.confidence:.0%}"
        lines.append(f"  [{seg.language.name}] {seg.role:12s} ({conf}) │ {seg.text[:60]}")

    lines.append("")
    lines.append(f"{c['cyan']}▸ Idiomas: {sorted(result.languages_detected)} "
                 f"({len(result.languages_detected)} detectados){c['reset']}")

    # Issues
    if result.issues:
        lines.append(f"\n{c['cyan']}▸ Issues:{c['reset']}")
        for issue in result.issues:
            icon = {"ERROR": f"{c['red']}✗", "WARNING": f"{c['yellow']}⚠",
                    "INFO": f"{c['cyan']}ℹ"}[issue.severity.value]
            lines.append(f"  {icon} [{issue.rule}]{c['reset']} {issue.message}")
            if issue.suggestion:
                lines.append(f"    {c['dim']}→ {issue.suggestion}{c['reset']}")

    # Score
    lines.append("")
    score_color = c['green'] if result.score >= 70 else (c['yellow'] if result.score >= 40 else c['red'])
    status = f"{c['green']}VÁLIDO{c['reset']}" if result.valid else f"{c['red']}INVÁLIDO{c['reset']}"
    lines.append(f"  Score: {score_color}{result.score:.0f}/100{c['reset']}  │  Estado: {status}")
    lines.append(f"{c['bold']}════════════════════════════════════════════{c['reset']}\n")

    return "\n".join(lines)


# ═══════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Validador de prompts Neopolilengua Funcional",
        epilog="Eto Demerzel — CC BY-NC-SA 4.0",
    )
    parser.add_argument("prompt", nargs="?", help="Prompt a validar")
    parser.add_argument("-f", "--file", help="Leer prompt desde archivo")
    parser.add_argument("-i", "--interactive", action="store_true",
                        help="Modo interactivo")
    parser.add_argument("--stdin", action="store_true",
                        help="Leer desde stdin")
    parser.add_argument("--json", action="store_true",
                        help="Salida en formato JSON")
    parser.add_argument("--no-color", action="store_true",
                        help="Sin colores ANSI")
    parser.add_argument("--help-rules", action="store_true",
                        help="Mostrar reglas de validación")

    args = parser.parse_args()

    if args.help_rules:
        print("""
Reglas de validación Neopolilengua Funcional:

  R1:MIN_LANG        Mínimo 3 idiomas distintos por prompt
  R2:IMPERATIVE_JA   Imperativos y prohibiciones en japonés (JA)
  R3:NO_PARALLEL     Sin traducciones paralelas del mismo contenido
  R4:DISTRIBUTION    Cada idioma cumple su rol funcional asignado
  R6:COMPOSITE_FLOW  El texto fluye como idioma emergente compuesto

Roles funcionales (Core-4):
  EN → estructura lógica, conectores, flujo
  DE → terminología técnica, precisión mecánica
  ES → carga emocional, énfasis, intención
  JA → imperativos, prohibiciones, jerarquía
""")
        return

    # Obtener prompt
    prompt = None
    if args.prompt:
        prompt = args.prompt
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            prompt = f.read().strip()
    elif args.stdin or not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()
    elif args.interactive:
        print("Neopolilengua Funcional — Validador Interactivo")
        print("Escribe 'exit' para salir.\n")
        while True:
            try:
                prompt = input("prompt> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if prompt.lower() in ("exit", "quit", "salir"):
                break
            if not prompt:
                continue
            result = validate(prompt)
            if args.json:
                print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
            else:
                print(format_result(result, color=not args.no_color))
        return
    else:
        parser.print_help()
        sys.exit(1)

    if not prompt:
        print("Error: prompt vacío", file=sys.stderr)
        sys.exit(1)

    result = validate(prompt)

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(format_result(result, color=not args.no_color))

    sys.exit(0 if result.valid else 1)


if __name__ == "__main__":
    main()
