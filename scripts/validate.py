#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para validar a estrutura de cross-references.
Verifica se os datasets estão acessíveis e se o processamento funciona.
"""
import json
from pathlib import Path


def check_structure():
    """Verifica a estrutura de diretórios."""
    base = Path(__file__).parent.parent.parent / "Datasets" / "cross_references"
    
    print("=" * 70)
    print("VALIDAÇÃO DA ESTRUTURA DE CROSS-REFERENCES")
    print("=" * 70 + "\n")
    
    # Verificar diretórios
    dirs = {
        "Base": base,
        "Raw": base / "raw",
        "Processed": base / "processed",
        "Unified": base / "unified"
    }
    
    print("1. ESTRUTURA DE DIRETÓRIOS:")
    for name, path in dirs.items():
        status = "✓" if path.exists() else "✗"
        print(f"   {status} {name}: {path}")
    
    # Verificar datasets raw
    print("\n2. DATASETS RAW:")
    raw_files = {
        "OpenBible": base / "raw" / "cross_references.txt",
        "SoulLiberty": base / "raw" / "bible-cross-reference-json"
    }
    
    for name, path in raw_files.items():
        if path.exists():
            if path.is_file():
                size_mb = path.stat().st_size / (1024 * 1024)
                print(f"   ✓ {name}: {size_mb:.2f} MB")
            else:
                file_count = len(list(path.glob("*.json")))
                print(f"   ✓ {name}: {file_count} arquivos JSON")
        else:
            print(f"   ✗ {name}: NÃO ENCONTRADO")
    
    # Verificar processed
    print("\n3. ARQUIVOS PROCESSADOS:")
    processed_files = {
        "Combined": base / "processed" / "combined_crossrefs.json",
        "Summary": base / "processed" / "summary.json"
    }
    
    for name, path in processed_files.items():
        if path.exists():
            size_mb = path.stat().st_size / (1024 * 1024)
            print(f"   ✓ {name}: {size_mb:.2f} MB")
            
            # Se for summary, ler e mostrar estatísticas
            if name == "Summary":
                try:
                    with path.open("r", encoding="utf-8") as f:
                        summary = json.load(f)
                    print(f"      - Total de versículos: {summary.get('total_sources', 0):,}")
                    print(f"      - Total de ligações: {summary.get('total_edges', 0):,}")
                    print(f"      - Média refs/versículo: {summary.get('avg_refs_per_source', 0)}")
                    print(f"      - Datasets: {', '.join(summary.get('datasets_present', []))}")
                except Exception as e:
                    print(f"      ⚠ Erro ao ler: {e}")
        else:
            print(f"   ✗ {name}: NÃO ENCONTRADO")
    
    # Verificar script de merge
    print("\n4. SCRIPT DE PROCESSAMENTO:")
    script_path = Path(__file__).parent / "merge_crossrefs.py"
    if script_path.exists():
        print(f"   ✓ merge_crossrefs.py disponível")
        print(f"   ℹ Execute: python {script_path.name}")
    else:
        print(f"   ✗ merge_crossrefs.py NÃO ENCONTRADO")
    
    # Teste de leitura rápida
    print("\n5. TESTE DE LEITURA:")
    combined_path = base / "processed" / "combined_crossrefs.json"
    if combined_path.exists():
        try:
            with combined_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Pegar primeiros versículos
            sample_verses = list(data.keys())[:3]
            print(f"   ✓ Carregado com sucesso")
            print(f"   ℹ Exemplos de versículos:")
            
            for verse in sample_verses:
                refs = data[verse]
                top_ref = refs[0] if refs else None
                if top_ref:
                    print(f"      • {verse} → {top_ref['to']} (score: {top_ref['score']})")
        except Exception as e:
            print(f"   ✗ Erro ao carregar: {e}")
    else:
        print(f"   ⚠ Arquivo combined_crossrefs.json não encontrado")
        print(f"   ℹ Execute merge_crossrefs.py para gerar")
    
    print("\n" + "=" * 70)
    print("FIM DA VALIDAÇÃO")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    check_structure()
