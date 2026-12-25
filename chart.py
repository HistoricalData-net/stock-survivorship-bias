"""Render the published figure from aggregate statistics using only Python."""

from html import escape

INK = "#102b47"
FAINT = "#4f6678"
BLUE = "#12649d"
ORANGE = "#bc4b22"
GRID = "#d9e3ea"


class Figure:
    def __init__(self, title, summary):
        self.nodes = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="980" height="550" '
            'viewBox="0 0 980 550" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(summary)}</desc>',
            '<rect width="980" height="550" rx="16" fill="#f7fafc"/>',
            '<g font-family="Arial, Helvetica, sans-serif">',
        ]

    def text(self, x, y, value, size=17, color=INK, weight=400, align="start"):
        self.nodes.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'
        )

    def line(self, x1, y1, x2, y2, color=GRID, width=1):
        self.nodes.append(
            f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>'
        )

    def dot(self, x, y, color):
        self.nodes.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/>')

    def square(self, x, y, color):
        self.nodes.append(f'<rect x="{x-6.5}" y="{y-6.5}" width="13" height="13" fill="{color}"/>')

    def finish(self):
        return "\n".join(self.nodes + ["</g>", "</svg>", ""])


def signed(value, unit):
    return f"{value:+.2f}{unit}".replace("-", "−")


def render(result):
    title = "What changes when the backtest drops TWTR?"
    f = Figure(title, "Equal initial weights. Same end date. Four overlapping holding periods.")
    f.text(36, 39, "HISTORICALDATA.NET    /    STOCK RESEARCH", 15, BLUE, 700)
    f.text(944, 39, "2022 CASE STUDY", 15, FAINT, 700, "end")
    f.text(36, 86, title, 32, INK, 700)
    f.text(36, 118, "Buy-and-hold returns through October 27  ·  Equal weights at each start  ·  Adjusted closes", 18, FAINT)
    f.dot(43, 155, BLUE)
    f.text(60, 161, "Original basket  /  KO, TSLA, TWTR", 17, BLUE, 700)
    f.square(425, 155, ORANGE)
    f.text(442, 161, "December 30 screen  /  KO, TSLA", 17, ORANGE, 700)
    f.line(36, 181, 944, 181)
    f.text(36, 211, "Start", 16, FAINT, 700)
    f.text(708, 211, "Original", 16, BLUE, 700, "end")
    f.text(816, 211, "Screened", 16, ORANGE, 700, "end")
    f.text(944, 211, "Gap (pp)", 16, INK, 700, "end")
    for tick in (-15, -10, -5, 0, 5, 10):
        x = 405 + tick * 16
        f.text(x, 211, f"{tick}%".replace("-", "−"), 15, FAINT, 400, "middle")
        f.line(x, 222, x, 449, FAINT if tick == 0 else GRID, 1.5 if tick == 0 else 1)
    for i, row in enumerate(result["first_session_of_each_month"]):
        y = 250 + 57 * i
        a, b = row["original_pct"], row["screened_pct"]
        x1, x2 = round(405 + a * 16, 2), round(405 + b * 16, 2)
        month = ("Jul", "Aug", "Sep", "Oct")[i]
        f.text(36, y + 6, f"{month} {int(row['start'][-2:])}", 18, INK, 700)
        f.line(x1, y, x2, y, "#a5b8c7", 4)
        f.dot(x1, y, BLUE)
        f.square(x2, y, ORANGE)
        f.text(708, y + 6, signed(a, "%"), 17, BLUE, 700, "end")
        f.text(816, y + 6, signed(b, "%"), 17, ORANGE, 700, "end")
        f.text(944, y + 6, signed(row["screened_minus_original_pp"], ""), 18, INK, 700, "end")
    f.line(36, 469, 944, 469)
    f.text(36, 501, "Gap = screened return minus original return, in percentage points. The four windows overlap.", 17)
    f.text(36, 529, "Source: HistoricalData.net free stock sample  /  Only the membership rule changes within each row.", 15, FAINT)
    return f.finish()
