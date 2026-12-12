"""Turn a validation result into KPIs and a small Markdown report."""
from .validator import ValidationResult


def compute_kpis(result: ValidationResult) -> dict:
    total = len(result.steps)
    reused = total - len(result.invalid_steps)
    return {
        "scenarios": result.scenario_count,
        "total_steps": total,
        "reused_steps": reused,
        # Share of generated steps that reuse an existing step definition.
        "step_reuse_rate": round(reused / total, 3) if total else 0.0,
        "valid": result.is_valid,
    }


def render_report(user_story: str, kpis: dict, result: ValidationResult) -> str:
    lines = [
        "# Generation report",
        "",
        f"**User story:** {' '.join(user_story.split())}",
        "",
        "| KPI | Value |",
        "|---|---|",
        f"| Scenarios | {kpis['scenarios']} |",
        f"| Steps | {kpis['total_steps']} |",
        f"| Steps reusing a definition | {kpis['reused_steps']} |",
        f"| Step-reuse rate | {kpis['step_reuse_rate']:.0%} |",
        f"| Valid | {'yes' if kpis['valid'] else 'no'} |",
    ]
    if result.invalid_steps:
        lines += ["", "## Steps with no matching definition", ""]
        lines += [f"- line {s.line_number}: `{s.keyword} {s.text}`" for s in result.invalid_steps]
    return "\n".join(lines) + "\n"
