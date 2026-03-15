# Bible Cross-References Dataset

Consolidated dataset of 1.1M+ biblical cross-references from two complementary sources: community-voted (OpenBible) and academic/historical (Treasury of Scripture Knowledge).

Part of the [NEUU](https://github.com/neuu-org) biblical scholarship ecosystem.

## Overview

| Metric | Value |
|--------|-------|
| Total cross-reference edges | 1,117,491 |
| Verses with references | 31,060 |
| Average references per verse | 39.67 (median: 28) |
| Maximum references | 342 (hub verses) |
| Old Testament coverage | 21,713 verses |
| New Testament coverage | 7,957 verses |
| Source overlap | 68% present in both sources |

## Sources

| Source | Type | Records | License |
|--------|------|---------|---------|
| [OpenBible.info](https://www.openbible.info/labs/cross-references/) | Community-voted TSV | 343,610 directed pairs | CC-BY 2016 |
| [SoulLiberty/TSK](https://github.com/noinkling/bible-cross-reference-json) | R.A. Torrey (1897), 32 JSON shards | 500,000+ references | Public domain |

## Pipeline

```
00_raw  --[merge.py]-->  01_processed  --[restructure]-->  02_unified
```

| Step | Script | Input | Output |
|------|--------|-------|--------|
| 0 | — | OpenBible TSV + SoulLiberty JSON | Raw source data |
| 1 | `merge.py` | 00_raw | 01_processed (combined_crossrefs.json, 214MB) |
| 2 | restructure | 01_processed | 02_unified (31,060 per-verse JSON files) |

## Repository Structure

```
bible-crossrefs-dataset/
├── data/
│   ├── 00_raw/
│   │   ├── openbible/
│   │   │   └── cross_references.txt         # TSV: From [TAB] To [TAB] Votes
│   │   └── souliberty/
│   │       ├── 1.json ... 32.json           # 32 shards
│   │       ├── LICENSE
│   │       └── README.md
│   ├── 01_processed/
│   │   └── combined_crossrefs.json          # Merged, normalized, bidirectional
│   └── 02_unified/
│       ├── verses/                          # 31,060 per-verse JSON files
│       │   ├── 1/, A/ ... Z/               # Organized by first letter
│       ├── indexes/
│       │   ├── by_book.json
│       │   └── by_vote_count.json
│       └── metadata/
│           └── generation_stats.json
├── scripts/
│   ├── merge.py                             # Merge sources into combined format
│   └── validate.py                          # Validate structure integrity
├── METHODOLOGY.md                           # Full merge methodology (10 sections)
├── CHANGELOG.md
└── LICENSE
```

## Data Formats

### 00_raw — Source Data

**OpenBible** (TSV):
```
Gen.1.1	John.1.1	42
Gen.1.1	Col.1.16	23
Gen.1.1	Heb.11.3	18
```

**SoulLiberty** (JSON shards):
```json
{
  "1": {
    "v": "GEN 1 1",
    "r": {"2063": "EXO 20 11", "26046": "JOH 1 1"}
  }
}
```

### 01_processed — Combined

```json
{
  "GEN.1.1": [
    {
      "to": "JHN.1.1",
      "votes": 42,
      "score": 44,
      "sources": {
        "openbible": {"votes": 42},
        "souliberty": {"present": true}
      }
    }
  ]
}
```

### 02_unified — Per-Verse Files

Each file contains verse metadata, cross-references with scores, and summary statistics.

## Merge Methodology

The merge pipeline:

1. **Normalize** all references to OSIS format (BOOK.CHAPTER.VERSE)
2. **Map** 86+ book name aliases to canonical codes
3. **Parse** both sources (TSV and JSON)
4. **Merge** with union + deduplication, preserving vote counts
5. **Enforce** bidirectionality (A→B implies B→A)
6. **Validate** format, bounds, and remove self-references

Score calculation: `score = votes + (number_of_sources * 2)`

> Full methodology: [METHODOLOGY.md](METHODOLOGY.md)

## Usage

```bash
# Re-run the merge from raw sources
python scripts/merge.py \
    --openbible data/00_raw/openbible/cross_references.txt \
    --souliberty data/00_raw/souliberty \
    --out-json data/01_processed/combined_crossrefs.json

# Validate structure
python scripts/validate.py
```

## Quality

- **Manual validation**: 97.3% approval rate on sampled references
- **Bidirectional coverage**: 99.5%
- **Source overlap**: 68% of references present in both sources

## License

OpenBible data: CC-BY 2016. SoulLiberty/TSK: public domain. Consolidated dataset and scripts: CC BY 4.0.

## Citation

```bibtex
@misc{neuu_bible_crossrefs_2026,
  title={Bible Cross-References Dataset},
  author={NEUU},
  year={2026},
  publisher={GitHub},
  url={https://github.com/neuu-org/bible-crossrefs-dataset}
}
```

## Related Datasets (NEUU Ecosystem)

- [bible-commentaries-dataset](https://github.com/neuu-org/bible-commentaries-dataset) — 31,218 patristic commentaries
- [bible-hybrid-search](https://github.com/neuu-org/bible-hybrid-search) — Hybrid retrieval research
- `bible-topics-dataset` — 7,873 unified topics (planned)
