from __future__ import annotations

import html
from datetime import UTC, datetime
from pathlib import Path

from etda.models import AnalysisResult


def write_reports(
    result: AnalysisResult,
    output_dir: Path,
    *,
    pdf: bool = False,
) -> tuple[Path, Path, Path | None]:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_md = output_dir / "report.md"
    report_html = output_dir / "report.html"
    report_pdf = output_dir / "report.pdf" if pdf else None

    markdown = render_markdown(result)
    report_md.write_text(markdown, encoding="utf-8")
    report_html.write_text(render_html(result), encoding="utf-8")
    if report_pdf is not None:
        write_pdf_report(result, report_pdf)
    return report_md, report_html, report_pdf


def render_markdown(result: AnalysisResult) -> str:
    generated = datetime.now(tz=UTC).replace(microsecond=0).isoformat()
    lines = [
        "# Engineering Test Data Report",
        "",
        f"Generated: {generated}",
        f"Source: `{result.dataset.source}`",
        f"Samples: {len(result.dataset.time)}",
        f"Time channel: {result.dataset.time_name or 'sample index'}",
        "",
        "## Channels",
        "",
    ]
    for stat in result.stats:
        lines.append(
            f"- **{stat.channel}** ({stat.kind}, {stat.unit or 'unitless'}): "
            f"min={_fmt(stat.minimum)}, max={_fmt(stat.maximum)}, "
            f"mean={_fmt(stat.mean)}, rms={_fmt(stat.rms)}, anomalies={stat.anomaly_count}"
        )
    lines.extend(["", "## Cleaning Actions", ""])
    if result.cleaning_actions:
        for action in result.cleaning_actions:
            lines.append(f"- {action.channel}: {action.action} ({action.count}) - {action.detail}")
    else:
        lines.append("- No cleaning actions were required.")

    lines.extend(["", "## Frequency Peaks", ""])
    if result.frequency_peaks:
        for peak in result.frequency_peaks[:10]:
            lines.append(
                f"- {peak.channel}: {_fmt(peak.frequency_hz)} Hz, amplitude={_fmt(peak.amplitude)}"
            )
    else:
        lines.append("- No frequency peaks detected.")

    lines.extend(["", "## Anomalies", ""])
    if result.anomalies:
        for anomaly in result.anomalies[:20]:
            lines.append(
                f"- {anomaly.channel} at t={_fmt(anomaly.time)}: "
                f"value={_fmt(anomaly.value)}, score={_fmt(anomaly.score)}"
            )
    else:
        lines.append("- No robust outliers detected.")

    lines.extend(["", "## Rainflow Cycles", ""])
    if result.rainflow_bins:
        for cycle in result.rainflow_bins[:20]:
            lines.append(
                f"- {cycle.channel}: range={_fmt(cycle.range_value)}, "
                f"mean={_fmt(cycle.mean_value)}, count={cycle.count}"
            )
    else:
        lines.append("- No fatigue cycles counted.")

    if result.warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in result.warnings)

    lines.extend(
        [
            "",
            "## Engineering Guardrail",
            "",
            "This report is an automated first-pass analysis. Verify calibration, units, "
            "sampling assumptions, filtering choices, and test context before sign-off.",
            "",
        ]
    )
    return "\n".join(lines)


def render_html(result: AnalysisResult) -> str:
    body = html.escape(render_markdown(result)).replace("\n", "<br>\n")
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Engineering Test Data Report</title>"
        "<style>body{font-family:Arial,sans-serif;max-width:960px;margin:40px auto;"
        "line-height:1.45} code{background:#f2f2f2;padding:2px 4px}</style>"
        "</head><body>"
        f"{body}"
        "</body></html>"
    )


def write_pdf_report(result: AnalysisResult, output_file: Path) -> Path:
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("Install PDF support with: pip install -e '.[pdf]'") from exc

    c = canvas.Canvas(str(output_file), pagesize=letter)
    width, height = letter
    x = 48
    y = height - 48
    for line in render_markdown(result).splitlines():
        if y < 48:
            c.showPage()
            y = height - 48
        c.drawString(x, y, line[:110])
        y -= 14
    c.save()
    return output_file


def _fmt(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:.6g}"
