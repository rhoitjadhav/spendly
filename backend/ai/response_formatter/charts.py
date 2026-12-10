"""ASCII chart rendering for markdown output."""

from ai.response_formatter.constants import CHART_CHARS


def _fmt_amount(v: float, unit: str = "₹") -> str:
    """Compact human format for chart axes: ₹3.85L / ₹106.2k / ₹649."""
    v = float(v)
    if abs(v) >= 1e5:
        return f"{unit}{v / 1e5:,.2f}L"
    if abs(v) >= 1e3:
        return f"{unit}{v / 1e3:,.1f}k"
    if v.is_integer():
        return f"{unit}{v:,.0f}"
    return f"{unit}{v:,.2f}"


def _render_bar(title: str, labels: list[str], values: list[float], unit: str = "₹") -> str:
    """Horizontal bars for ranking/comparison."""
    width = 36
    peak = max(abs(float(v)) for v in values) or 1
    decimals = 0 if all(float(v).is_integer() for v in values) else 2
    lines = [f"{title} ({unit})"]
    for label, value in zip(labels, values):
        v = float(value)
        bar = "█" * (max(1, round(abs(v) / peak * width)) if v != 0 else 0)
        lines.append(f"{label[:20]:<20}│{bar} {unit}{v:,.{decimals}f}")
    return "\n".join(lines)


def _render_line(title: str, labels: list[str], values: list[float], unit: str = "₹") -> str:
    """Trend over time with ● markers."""
    vals = [float(v) for v in values]
    if len(vals) < 2:
        raise ValueError("line chart needs at least 2 points")
    rows_n = 8
    lo, hi = min(vals), max(vals)
    if hi == lo:
        hi = lo + 1.0
    cellw = max(2, min(8, max(len(str(l)) for l in labels)))
    grid = [[" "] * len(vals) for _ in range(rows_n)]
    for i, v in enumerate(vals):
        r = round((v - lo) / (hi - lo) * (rows_n - 1))
        grid[rows_n - 1 - r][i] = "●"
    yw = len(_fmt_amount(hi, unit))
    lines = [f"{title} ({unit})"]
    for r in range(rows_n):
        level = lo + (hi - lo) * (rows_n - 1 - r) / (rows_n - 1)
        cells = "".join(c.ljust(cellw) for c in grid[r])
        lines.append(f"{_fmt_amount(level, unit):>{yw}} ┤ {cells}")
    lines.append(" " * (yw + 1) + "└" + "─" * (len(vals) * (cellw + 1) - 1))
    lines.append(" " * (yw + 2) + " ".join(str(l)[:cellw].ljust(cellw) for l in labels))
    return "\n".join(lines)


def _render_stacked(title: str, labels: list[str], values: list[float], unit: str = "₹") -> str:
    """100% stacked bar with legend and percentages."""
    vals = [abs(float(v)) for v in values]
    total = sum(vals)
    if total <= 0:
        raise ValueError("stacked chart needs a positive total")
    width = 40
    counts = [int(v / total * width) for v in vals]
    i = 0
    while sum(counts) < width:
        counts[i % len(counts)] += 1
        i += 1
    bar = "".join(CHART_CHARS[i % len(CHART_CHARS)] * c for i, c in enumerate(counts))
    lines = [f"{title} — composition of {unit}{total:,.2f}", f"[{bar}]"]
    for i in sorted(range(len(vals)), key=lambda j: -vals[j]):
        lines.append(
            f"{CHART_CHARS[i % len(CHART_CHARS)]} {str(labels[i])[:24]}: "
            f"{vals[i] / total * 100:.1f}%  ({unit}{vals[i]:,.2f})"
        )
    return "\n".join(lines)


def _render_histogram(title: str, labels: list[str], values: list[float], unit: str = "₹") -> str:
    """Distribution with vertical bars."""
    vals = [float(v) for v in values]
    if not vals:
        raise ValueError("histogram needs values")
    rows_n = 8
    peak = max(vals) or 1.0
    cellw = max(4, min(12, max(len(str(l)) for l in labels)))
    heights = [max(1, round(v / peak * rows_n)) if v > 0 else 0 for v in vals]
    lines = [f"{title} (count per bin)"]
    for r in range(rows_n, 0, -1):
        cells = "".join(("█" if h >= r else " ").ljust(cellw) for h in heights)
        lines.append(f"{round(peak * r / rows_n):>8} │ {cells}")
    content_w = len(vals) * (cellw + 1) - 1
    lines.append(f"{'':>8} └{'─' * (content_w + 2)}")
    lines.append(f"{'':>10} " + " ".join(str(l)[:cellw].ljust(cellw) for l in labels))
    return "\n".join(lines)


def _render_scatter(title: str, xvalues: list[float], values: list[float], unit: str = "₹") -> str:
    """Two numeric series as points on grid."""
    xs, ys = [float(x) for x in xvalues], [float(y) for y in values]
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("scatter needs >= 2 (x, y) pairs")
    W, H = 40, 10
    xlo, xhi = min(xs), max(xs)
    ylo, yhi = min(ys), max(ys)
    if xhi == xlo:
        xhi = xlo + 1.0
    if yhi == ylo:
        yhi = ylo + 1.0
    grid = [[" "] * W for _ in range(H)]
    for x, y in zip(xs, ys):
        c = round((x - xlo) / (xhi - xlo) * (W - 1))
        grid[H - 1 - round((y - ylo) / (yhi - ylo) * (H - 1))][c] = "●"
    yw = len(_fmt_amount(yhi, unit))
    lines = [f"{title} ({unit})"]
    for r in range(H):
        yv = ylo + (yhi - ylo) * (H - 1 - r) / (H - 1)
        lines.append(f"{_fmt_amount(yv, unit):>{yw}} ┤ " + "".join(grid[r]))
    lines.append(" " * (yw + 1) + "└" + "─" * W)
    left, right = _fmt_amount(xlo, unit), _fmt_amount(xhi, unit)
    lines.append(" " * (yw + 2) + left.ljust(W - len(right)) + right)
    return "\n".join(lines)


def make_chart(
    chart_type: str,
    title: str,
    labels: list[str] | None = None,
    values: list[float] | None = None,
    unit: str = "₹",
    xvalues: list[float] | None = None,
) -> dict:
    """Render chart as markdown code block."""
    if chart_type == "scatter":
        if not xvalues or not values:
            raise ValueError("scatter needs xvalues and values")
        block = _render_scatter(title, xvalues, values, unit)
    else:
        renderers = {
            "bar": _render_bar,
            "line": _render_line,
            "stacked": _render_stacked,
            "histogram": _render_histogram,
        }
        if chart_type not in renderers:
            raise ValueError(f"unknown chart_type {chart_type}")
        if not labels or not values or len(labels) != len(values):
            raise ValueError("labels and values must match")
        block = renderers[chart_type](title, [str(l) for l in labels], list(values), unit)
    return {"markdown": f"```text\n{block}\n```"}
