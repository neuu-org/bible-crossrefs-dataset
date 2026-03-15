#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script standalone para mesclar datasets de referências cruzadas.
Consolida dados do OpenBible e SoulLiberty em formato unificado.

Uso:
    python merge_crossrefs.py [--openbible PATH] [--souliberty PATH] [--out-json PATH] [--out-summary PATH]
"""
from __future__ import annotations

import argparse
import copy
import json
from collections import defaultdict
from pathlib import Path

BOOK_ALIASES = {
    "GEN": "GEN", "GENESIS": "GEN", "GN": "GEN",
    "EX": "EXO", "EXO": "EXO", "EXOD": "EXO", "EXODUS": "EXO",
    "LEV": "LEV", "LEVITICUS": "LEV",
    "NUM": "NUM", "NUMBERS": "NUM",
    "DEU": "DEU", "DEUT": "DEU", "DEUTERONOMY": "DEU",
    "JOS": "JOS", "JOSH": "JOS", "JOSHUA": "JOS",
    "JDG": "JDG", "JUDG": "JDG", "JUDGES": "JDG",
    "RUT": "RUT", "RUTH": "RUT",
    "1SA": "1SA", "1SAM": "1SA", "1SAMUEL": "1SA",
    "2SA": "2SA", "2SAM": "2SA", "2SAMUEL": "2SA",
    "1KI": "1KI", "1KGS": "1KI", "1KINGS": "1KI",
    "2KI": "2KI", "2KGS": "2KI", "2KINGS": "2KI",
    "1CH": "1CH", "1CHR": "1CH", "1CHRONICLES": "1CH",
    "2CH": "2CH", "2CHR": "2CH", "2CHRONICLES": "2CH",
    "EZR": "EZR", "EZRA": "EZR",
    "NEH": "NEH", "NEHEMIAH": "NEH",
    "EST": "EST", "ESTH": "EST", "ESTHER": "EST",
    "JOB": "JOB",
    "PS": "PSA", "PSA": "PSA", "PSALM": "PSA", "PSALMS": "PSA",
    "PRO": "PRO", "PROV": "PRO", "PROVERBS": "PRO",
    "ECC": "ECC", "ECCL": "ECC", "ECCLESIASTES": "ECC",
    "SONG": "SNG", "SONGOFSOLOMON": "SNG", "SONGOFSONGS": "SNG", "SNG": "SNG", "SOS": "SNG",
    "ISA": "ISA", "ISAIAH": "ISA",
    "JER": "JER", "JEREMIAH": "JER",
    "LAM": "LAM", "LAMENTATIONS": "LAM",
    "EZE": "EZE", "EZEK": "EZE", "EZEKIEL": "EZE",
    "DAN": "DAN", "DANIEL": "DAN",
    "HOS": "HOS", "HOSEA": "HOS",
    "JOE": "JOE", "JOEL": "JOE",
    "AMO": "AMO", "AMOS": "AMO",
    "OBA": "OBA", "OBAD": "OBA", "OBADIAH": "OBA",
    "JON": "JON", "JONAH": "JON",
    "MIC": "MIC", "MICAH": "MIC",
    "NAM": "NAM", "NAH": "NAM", "NAHUM": "NAM",
    "HAB": "HAB", "HABAKKUK": "HAB",
    "ZEP": "ZEP", "ZEPH": "ZEP", "ZEPHANIAH": "ZEP",
    "HAG": "HAG", "HAGGAI": "HAG",
    "ZEC": "ZEC", "ZECH": "ZEC", "ZECHARIAH": "ZEC",
    "MAL": "MAL", "MALACHI": "MAL",
    "MAT": "MAT", "MATT": "MAT", "MATTHEW": "MAT",
    "MRK": "MRK", "MARK": "MRK", "MAR": "MRK",
    "LUK": "LUK", "LUKE": "LUK",
    "JHN": "JHN", "JOH": "JHN", "JOHN": "JHN",
    "ACT": "ACT", "ACTS": "ACT",
    "ROM": "ROM", "ROMANS": "ROM",
    "1CO": "1CO", "1COR": "1CO", "1CORINTHIANS": "1CO",
    "2CO": "2CO", "2COR": "2CO", "2CORINTHIANS": "2CO",
    "GAL": "GAL", "GALATIANS": "GAL",
    "EPH": "EPH", "EPHESIANS": "EPH",
    "PHP": "PHP", "PHI": "PHP", "PHIL": "PHP", "PHILIPPIANS": "PHP",
    "COL": "COL", "COLOSSIANS": "COL",
    "1TH": "1TH", "1THESS": "1TH", "1THESSALONIANS": "1TH",
    "2TH": "2TH", "2THESS": "2TH", "2THESSALONIANS": "2TH",
    "1TI": "1TI", "1TIM": "1TI", "1TIMOTHY": "1TI",
    "2TI": "2TI", "2TIM": "2TI", "2TIMOTHY": "2TI",
    "TIT": "TIT", "TITUS": "TIT",
    "PHM": "PHM", "PHLM": "PHM", "PHILEM": "PHM", "PHILEMON": "PHM",
    "HEB": "HEB", "HEBREWS": "HEB",
    "JAS": "JAS", "JAM": "JAS", "JAMES": "JAS",
    "1PE": "1PE", "1PET": "1PE", "1PETER": "1PE",
    "2PE": "2PE", "2PET": "2PE", "2PETER": "2PE",
    "1JN": "1JN", "1JO": "1JN", "1JOHN": "1JN",
    "2JN": "2JN", "2JO": "2JN", "2JOHN": "2JN",
    "3JN": "3JN", "3JO": "3JN", "3JOHN": "3JN",
    "JUD": "JUD", "JDE": "JUD", "JUDE": "JUD",
    "REV": "REV", "REVELATION": "REV"
}


def sanitize_book(token: str) -> str:
    cleaned = "".join(ch for ch in token if ch.isalnum()).upper()
    if cleaned not in BOOK_ALIASES:
        raise ValueError(f"Livro desconhecido: {token}")
    return BOOK_ALIASES[cleaned]


def to_osis(book: str, chapter: int, verse: int) -> str:
    return f"{book}.{chapter}.{verse}"


def parse_openbible_reference(ref: str) -> tuple[str, int, int]:
    parts = ref.split(".")
    if len(parts) != 3:
        raise ValueError(f"Referência inválida: {ref}")
    book = sanitize_book(parts[0])
    chapter = int(parts[1])
    verse = int(parts[2])
    return book, chapter, verse


def expand_openbible_range(ref: str) -> list[str]:
    if "-" not in ref:
        book, chapter, verse = parse_openbible_reference(ref)
        return [to_osis(book, chapter, verse)]

    start_raw, end_raw = ref.split("-")
    start = parse_openbible_reference(start_raw)
    end = parse_openbible_reference(end_raw)

    if start[0] != end[0] or start[1] != end[1]:
        return [to_osis(*start), to_osis(*end)]

    book = start[0]
    chapter = start[1]
    start_verse = start[2]
    end_verse = end[2]
    if end_verse < start_verse:
        raise ValueError(f"Intervalo invertido: {ref}")

    return [to_osis(book, chapter, v) for v in range(start_verse, end_verse + 1)]


def load_openbible(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        header = handle.readline()
        if not header:
            return
        for line in handle:
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            source = parts[0]
            target = parts[1]
            try:
                votes = int(parts[2])
            except ValueError:
                votes = 0

            for src in expand_openbible_range(source):
                for dst in expand_openbible_range(target):
                    yield src, dst, votes


def parse_souliberty_ref(token: str) -> tuple[str, int, int]:
    parts = token.split()
    if len(parts) != 3:
        raise ValueError(f"Formato inesperado: {token}")
    book = sanitize_book(parts[0])
    chapter = int(parts[1])
    verse = int(parts[2])
    return book, chapter, verse


def load_souliberty(folder: Path):
    for shard in sorted(folder.glob("*.json")):
        data = json.loads(shard.read_text(encoding="utf-8"))
        for record in data.values():
            frm_book, frm_chapter, frm_verse = parse_souliberty_ref(record["v"])
            frm = to_osis(frm_book, frm_chapter, frm_verse)
            for target in record.get("r", {}).values():
                to_book, to_chapter, to_verse = parse_souliberty_ref(target)
                yield frm, to_osis(to_book, to_chapter, to_verse)


def add_edge(edge_map, origin, destination, dataset, votes=0):
    key = (origin, destination)
    slot = edge_map.setdefault(key, {"sources": {}, "votes": 0})
    source_info = slot["sources"].setdefault(dataset, {})
    if votes:
        source_info["votes"] = source_info.get("votes", 0) + votes
        slot["votes"] += votes
    else:
        source_info["present"] = True


def ensure_symmetry(edge_map):
    for (origin, destination), payload in list(edge_map.items()):
        reverse_key = (destination, origin)
        if reverse_key not in edge_map:
            edge_map[reverse_key] = copy.deepcopy(payload)
            edge_map[reverse_key]["generated_reverse"] = True


def build_output(edge_map):
    by_source = defaultdict(list)
    for (origin, destination), payload in edge_map.items():
        sources = payload["sources"]
        score = payload["votes"] + len(sources)
        entry = {
            "to": destination,
            "votes": payload["votes"],
            "score": score,
            "sources": sources,
        }
        if payload.get("generated_reverse"):
            entry["generated_reverse"] = True
        by_source[origin].append(entry)

    for origin, items in by_source.items():
        items.sort(key=lambda item: (-item["score"], item["to"]))

    return by_source


def summarize(edge_map, by_source):
    dataset_names = set()
    for payload in edge_map.values():
        dataset_names.update(payload["sources"].keys())
    return {
        "total_edges": len(edge_map),
        "total_sources": len(by_source),
        "avg_refs_per_source": round(sum(len(v) for v in by_source.values()) / max(len(by_source), 1), 2),
        "datasets_present": sorted(dataset_names),
    }


def merge_cross_reference_datasets(
    openbible_path: Path,
    souliberty_path: Path,
    out_json: Path,
    out_summary: Path,
    progress=None,
):
    """Merge cross-reference datasets and write processed outputs."""
    def report(message: str) -> None:
        if progress:
            progress(message)

    edge_map = {}

    report(f"Carregando dados do OpenBible a partir de {openbible_path}...")
    open_edges = 0
    for origin, destination, votes in load_openbible(openbible_path):
        add_edge(edge_map, origin, destination, "openbible", votes=votes)
        open_edges += 1
        if progress and open_edges % 100000 == 0:
            report(f"OpenBible: {open_edges:,} ligações processadas")
    report(f"OpenBible concluído com {open_edges:,} ligações processadas")

    report(f"Carregando dados do SoulLiberty a partir de {souliberty_path}...")
    souliberty_edges = 0
    for origin, destination in load_souliberty(souliberty_path):
        add_edge(edge_map, origin, destination, "souliberty")
        souliberty_edges += 1
        if progress and souliberty_edges % 100000 == 0:
            report(f"SoulLiberty: {souliberty_edges:,} ligações processadas")
    report(f"SoulLiberty concluído com {souliberty_edges:,} ligações processadas")

    report("Garantindo simetria das ligações...")
    ensure_symmetry(edge_map)

    report("Construindo saída consolidada...")
    combined = build_output(edge_map)
    summary = summarize(edge_map, combined)

    report(f"Gravando JSON combinado em {out_json}...")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(dict(combined), indent=2, ensure_ascii=False), encoding="utf-8")

    report(f"Gravando resumo em {out_summary}...")
    out_summary.parent.mkdir(parents=True, exist_ok=True)
    out_summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    report("Mescla concluída")
    return summary, combined


def main():
    parser = argparse.ArgumentParser(description="Mescla datasets de referências cruzadas")
    
    # Valores padrão baseados na estrutura do TCC
    default_base = Path(__file__).parent.parent.parent / "Datasets" / "cross_references"
    
    parser.add_argument(
        "--openbible", 
        default=str(default_base / "raw" / "cross_references.txt"),
        help="Arquivo TSV do OpenBible"
    )
    parser.add_argument(
        "--souliberty", 
        default=str(default_base / "raw" / "bible-cross-reference-json"),
        help="Pasta com JSON do SoulLiberty"
    )
    parser.add_argument(
        "--out-json", 
        default=str(default_base / "processed" / "combined_crossrefs.json"),
        help="Arquivo JSON de saída"
    )
    parser.add_argument(
        "--out-summary", 
        default=str(default_base / "processed" / "summary.json"),
        help="Arquivo JSON de resumo"
    )
    args = parser.parse_args()

    openbible_path = Path(args.openbible)
    souliberty_path = Path(args.souliberty)
    out_json = Path(args.out_json)
    out_summary = Path(args.out_summary)
    
    print(f"\n{'='*70}")
    print("PROCESSAMENTO DE REFERÊNCIAS CRUZADAS")
    print(f"{'='*70}\n")
    print(f"OpenBible:  {openbible_path}")
    print(f"SoulLiberty: {souliberty_path}")
    print(f"Output JSON: {out_json}")
    print(f"Summary:     {out_summary}\n")
    
    summary, _ = merge_cross_reference_datasets(
        openbible_path, 
        souliberty_path, 
        out_json, 
        out_summary, 
        progress=print
    )

    print(f"\n{'='*70}")
    print("RESULTADOS")
    print(f"{'='*70}")
    print(f"Total de versículos com referências: {summary['total_sources']:,}")
    print(f"Total de ligações: {summary['total_edges']:,}")
    print(f"Média de refs por versículo: {summary['avg_refs_per_source']}")
    print(f"Datasets incluídos: {', '.join(summary['datasets_present'])}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
