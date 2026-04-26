"""Human-readable health report generation for dataset scans."""

from __future__ import annotations

from typing import Any, Dict

def generate_health_report_text(report_data: Dict[str, Any]) -> str:
    """Render dataset intelligence output as plain-text report.

    Args:
        report_data: Dictionary from ``DatasetIntelligenceEngine.scan`` or a
            compatibility-equivalent structure.

    Returns:
        A formatted multi-line text report.
    """
    lines = []
    lines.append("="*50)
    lines.append("     DATASET INTELLIGENCE HEALTH REPORT")
    lines.append("="*50)
    
    # Score
    score = report_data.get('Health_Score', {})
    total_score = score.get("Total_Score_100", score.get("score", "N/A"))
    level = score.get("Level", score.get("quality", "Unknown"))
    lines.append(f"HEALTH SCORE: {total_score} / 100 ({level})")
    lines.append("-"*50)
    
    # Summary
    summary = report_data.get('Summary', {})
    lines.append(f"Total Rows: {summary.get('num_rows', 0)}")
    lines.append(f"Total Columns: {summary.get('num_columns', 0)}")
    lines.append(f"Memory Usage: {summary.get('memory_usage_mb', 0)} MB")
    
    # Missing
    lines.append("\n[!] MISSING DATA")
    missing = report_data.get('Missing', {})
    cols_missing = missing.get('columns', [])
    if not cols_missing:
        lines.append("  No missing data found.")
    else:
        for m in cols_missing[:5]: # Top 5
             # handle dict keys dynamically depending on pandas internal structures
             col_name = m.get('index', list(m.keys())[0])
             pct = m.get('missing_percentage', 0)
             lines.append(f"  - {col_name}: {pct:.1f}% missing")
        if len(cols_missing) > 5:
             lines.append(f"  ... and {len(cols_missing) - 5} more.")
             
    # Duplicates
    lines.append("\n[!] DUPLICATES")
    dups = report_data.get('Duplicates', {})
    lines.append(f"  Exact duplicate rows: {dups.get('exact_duplicates_to_drop', 0)}")
    
    # Recommendations
    lines.append("\n[*] AUTOMATED RECOMMENDATIONS")
    recs = report_data.get('Recommendations', [])
    if not recs:
         lines.append("  Dataset looks incredibly clean! No actions required.")
    for r in recs:
         if isinstance(r, dict):
             lines.append(
                 f"  > {r.get('column', 'unknown')}: {r.get('issue', 'issue detected')} -> {r.get('recommendation', 'review manually')}"
             )
         else:
             lines.append(f"  > {r}")
         
    lines.append("="*50)
    return "\n".join(lines)
