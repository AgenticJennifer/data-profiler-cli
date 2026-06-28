"""
Phase 4: schema documentation.

Takes the JSON output of phases 1-3 and renders a readable Markdown
report. This is intentionally the only place that produces prose —
everything upstream stays structured data so it's testable and reusable
outside the CLI.
"""


def render_markdown(structural: dict, columns: dict, quality: dict, source_name: str = "dataset") -> str:
    lines = []
    lines.append(f"# Data Profile: {source_name}")
    lines.append("")
    lines.append("## Structural Overview")
    lines.append("")
    lines.append(f"- **Rows:** {structural['n_rows']:,}")
    lines.append(f"- **Columns:** {structural['n_columns']}")
    lines.append(f"- **Memory:** {structural['memory_usage_bytes'] / 1024:.1f} KB")
    lines.append(f"- **Total nulls:** {structural['total_nulls']:,}")
    lines.append(f"- **Duplicate rows:** {structural['duplicate_row_count']:,}")
    if structural["fully_null_columns"]:
        lines.append(f"- **Fully null columns:** {', '.join(structural['fully_null_columns'])}")
    lines.append("")

    lines.append("## Column Profiles")
    lines.append("")
    for col, profile in columns.items():
        lines.append(f"### `{col}`")
        lines.append(f"- type: {profile['dtype']} ({profile['kind']})")
        lines.append(f"- null: {profile['null_pct']}%")
        if profile["kind"] == "numeric" and not profile.get("empty"):
            lines.append(
                f"- range: {profile['min']:.2f} to {profile['max']:.2f}, "
                f"mean {profile['mean']:.2f}, median {profile['median']:.2f}"
            )
            if profile["outlier_count"] > 0:
                lines.append(f"- **outliers:** {profile['outlier_count']} ({profile['outlier_pct']}%)")
        elif profile["kind"] == "categorical" and not profile.get("empty"):
            lines.append(f"- unique values: {profile['unique_count']} (ratio {profile['unique_ratio']})")
            if profile.get("looks_like_id"):
                lines.append("- **flag:** every value unique — likely an ID column")
            if profile["top_values"]:
                top_str = ", ".join(f"{k} ({v})" for k, v in list(profile["top_values"].items())[:3])
                lines.append(f"- top values: {top_str}")
        lines.append("")

    lines.append("## Quality Assessment")
    lines.append("")
    if quality["total_columns_flagged"] == 0:
        lines.append("No quality issues flagged.")
    else:
        lines.append(f"**{quality['total_columns_flagged']} column(s) flagged:**")
        lines.append("")
        for col, issues in quality["columns_with_issues"].items():
            lines.append(f"- **`{col}`**:")
            if issues.get("mixed_types"):
                lines.append("  - mixed types within column")
            if issues.get("numeric_stored_as_string"):
                lines.append("  - looks numeric but stored as string")
            if "placeholder_strings" in issues:
                vals = ", ".join(issues["placeholder_strings"]["values"])
                lines.append(f"  - placeholder strings present: {vals}")
            if "suspicious_numeric_sentinels" in issues:
                vals = ", ".join(str(v) for v in issues["suspicious_numeric_sentinels"]["values"])
                lines.append(f"  - suspicious sentinel values: {vals}")
    lines.append("")

    return "\n".join(lines)
