from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SCREENSHOTS = DOCS / "screenshots"
DIAGRAMS = DOCS / "diagrams"
ASSETS = DOCS / "assets"

BG = "#0d1117"
PANEL = "#161b22"
PANEL_2 = "#1f2937"
ACCENT = "#58a6ff"
ACCENT_2 = "#86b9ba"
TEXT = "#ffffff"
MUTED = "#8b949e"
SUCCESS = "#3fb950"
DANGER = "#f85149"
WARNING = "#d29922"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def ensure_dirs() -> None:
    for path in (SCREENSHOTS, DIAGRAMS, ASSETS):
        path.mkdir(parents=True, exist_ok=True)


def rounded(draw: ImageDraw.ImageDraw, box, radius: int, fill: str, outline: str | None = None) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, fnt) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        width = draw.textbbox((0, 0), candidate, font=fnt)[2]
        if width <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_banner() -> None:
    image = Image.new("RGB", (1280, 360), BG)
    draw = ImageDraw.Draw(image)
    title_text = "Python Automation · Data Pipelines · Analytics Dashboards"
    title_font = font(50, bold=True)
    while draw.textbbox((0, 0), title_text, font=title_font)[2] > 1080:
        title_font = font(title_font.size - 2, bold=True)
    subtitle_font = font(26)
    small_font = font(18)

    for i in range(0, 1280, 80):
        draw.line((i, 0, i - 240, 360), fill="#111827", width=1)

    rounded(draw, (60, 70, 1220, 290), 28, "#111827", "#30363d")
    draw.text((100, 115), title_text, font=title_font, fill=TEXT)
    draw.text(
        (102, 185),
        "From raw data to production-style business tools",
        font=subtitle_font,
        fill=MUTED,
    )
    chips = ["FastAPI", "PostgreSQL", "pandas", "Playwright", "Docker", "Streamlit"]
    x = 100
    for chip in chips:
        w = draw.textbbox((0, 0), chip, font=small_font)[2] + 30
        rounded(draw, (x, 235, x + w, 272), 18, "#0b253d", "#1f6feb")
        draw.text((x + 15, 242), chip, font=small_font, fill=ACCENT)
        x += w + 12

    image.save(ASSETS / "github-banner.png")


def draw_architecture() -> None:
    image = Image.new("RGB", (1400, 820), BG)
    draw = ImageDraw.Draw(image)
    title_font = font(42, bold=True)
    box_font = font(24, bold=True)
    text_font = font(18)

    draw.text((70, 45), "Market Intelligence Platform Architecture", font=title_font, fill=TEXT)
    nodes = [
        ("Data Sources", "Competitor site\nMarketplace\nMock API\nSupplier CSV", 70, 145),
        ("Collectors", "Playwright scraper\nHTTP API collector\nCSV ingestion", 360, 145),
        ("Raw Data Layer", "Raw snapshots\nValidation status\nError details", 650, 145),
        ("Validation", "Schema checks\nDeduplication\nNormalization", 940, 145),
        ("PostgreSQL", "sources\nproducts\nprice_history\nalerts\ncollection_runs", 360, 435),
        ("Analytics Layer", "Price index\nAnomalies\nOutliers\nVolatility", 650, 435),
        ("Delivery", "FastAPI\nStreamlit\nTelegram\nPrometheus", 940, 435),
    ]
    for title, body, x, y in nodes:
        rounded(draw, (x, y, x + 230, y + 170), 18, PANEL, "#30363d")
        draw.text((x + 22, y + 22), title, font=box_font, fill=ACCENT)
        draw.multiline_text((x + 22, y + 70), body, font=text_font, fill=TEXT, spacing=7)

    arrows = [
        ((300, 230), (360, 230)),
        ((590, 230), (650, 230)),
        ((880, 230), (940, 230)),
        ((1055, 315), (505, 435)),
        ((590, 520), (650, 520)),
        ((880, 520), (940, 520)),
    ]
    for start, end in arrows:
        draw.line((*start, *end), fill=ACCENT_2, width=4)
        ex, ey = end
        draw.polygon([(ex, ey), (ex - 12, ey - 8), (ex - 12, ey + 8)], fill=ACCENT_2)

    image.save(DIAGRAMS / "architecture.png")


def draw_database_schema() -> None:
    image = Image.new("RGB", (1500, 980), BG)
    draw = ImageDraw.Draw(image)
    title_font = font(42, bold=True)
    table_font = font(23, bold=True)
    field_font = font(17)
    draw.text((60, 40), "Database Schema", font=title_font, fill=TEXT)

    tables = [
        ("sources", ["id PK", "name", "type", "base_url", "is_active"], 70, 240),
        ("products", ["id PK", "external_id", "source_id FK", "name", "category", "brand"], 430, 120),
        ("price_history", ["id PK", "product_id FK", "price", "currency", "availability", "collected_at"], 800, 120),
        ("price_alerts", ["id PK", "product_id FK", "alert_type", "old_value", "new_value", "change_percent"], 1160, 120),
        ("collection_runs", ["id PK", "source_id FK", "started_at", "finished_at", "status", "errors_count"], 430, 560),
        ("raw_product_snapshots", ["id PK", "source_id FK", "external_id", "payload JSON", "validation_status", "collected_at"], 800, 560),
    ]
    boxes = {}
    for table, fields, x, y in tables:
        height = 85 + len(fields) * 34
        rounded(draw, (x, y, x + 280, y + height), 14, PANEL, "#30363d")
        draw.text((x + 18, y + 18), table, font=table_font, fill=ACCENT)
        for idx, field in enumerate(fields):
            draw.text((x + 24, y + 64 + idx * 34), field, font=field_font, fill=TEXT)
        boxes[table] = (x, y, x + 280, y + height)

    def edge(table: str, side: str) -> tuple[int, int]:
        x1, y1, x2, y2 = boxes[table]
        if side == "right":
            return x2, (y1 + y2) // 2
        if side == "left":
            return x1, (y1 + y2) // 2
        if side == "bottom":
            return (x1 + x2) // 2, y2
        return (x1 + x2) // 2, y1

    def connector(points: list[tuple[int, int]]) -> None:
        for start, end in zip(points, points[1:]):
            draw.line((*start, *end), fill=ACCENT_2, width=3)
        ex, ey = points[-1]
        px, py = points[-2]
        if abs(ex - px) >= abs(ey - py) and ex >= px:
            arrow = [(ex, ey), (ex - 12, ey - 7), (ex - 12, ey + 7)]
        elif abs(ex - px) >= abs(ey - py):
            arrow = [(ex, ey), (ex + 12, ey - 7), (ex + 12, ey + 7)]
        elif ey >= py:
            arrow = [(ex, ey), (ex - 7, ey - 12), (ex + 7, ey - 12)]
        else:
            arrow = [(ex, ey), (ex - 7, ey + 12), (ex + 7, ey + 12)]
        draw.polygon(arrow, fill=ACCENT_2)

    connector([edge("sources", "right"), edge("products", "left")])
    connector([edge("products", "right"), edge("price_history", "left")])
    connector([edge("price_history", "right"), edge("price_alerts", "left")])
    connector([edge("sources", "bottom"), (210, 890), (570, 890), edge("collection_runs", "bottom")])
    connector([edge("sources", "bottom"), (210, 930), (940, 930), edge("raw_product_snapshots", "bottom")])

    image.save(DIAGRAMS / "database_schema.png")


def draw_telegram_example() -> None:
    image = Image.new("RGB", (900, 520), BG)
    draw = ImageDraw.Draw(image)
    title_font = font(34, bold=True)
    msg_font = font(22)
    small_font = font(18)
    draw.text((50, 42), "Telegram Alert Example", font=title_font, fill=TEXT)
    rounded(draw, (70, 120, 830, 430), 26, "#0f2f4d", "#1f6feb")
    lines = [
        "Market alert: PRICE_DROP",
        "Product: CarryPro Laptop Sleeve",
        "Old: 38.00 USD",
        "New: 29.00 USD",
        "Change: -23.7%",
        "Source: Marketplace B",
    ]
    y = 165
    for line in lines:
        color = DANGER if "PRICE_DROP" in line or "Change" in line else TEXT
        draw.text((110, y), line, font=msg_font, fill=color)
        y += 42
    draw.text((110, 450), "Automated by Market Intelligence Platform", font=small_font, fill=MUTED)
    image.save(SCREENSHOTS / "telegram-alert-example.png")


def draw_price_history_chart() -> None:
    image = Image.new("RGB", (1100, 620), BG)
    draw = ImageDraw.Draw(image)
    title_font = font(34, bold=True)
    label_font = font(18)
    draw.text((55, 40), "Price History Chart", font=title_font, fill=TEXT)
    chart = (90, 120, 1020, 520)
    rounded(draw, chart, 16, PANEL, "#30363d")
    left, top, right, bottom = chart
    plot = (left + 70, top + 50, right - 45, bottom - 70)
    draw.line((plot[0], plot[3], plot[2], plot[3]), fill=MUTED, width=2)
    draw.line((plot[0], plot[1], plot[0], plot[3]), fill=MUTED, width=2)
    series = {
        "Competitor A": ([760, 755, 740, 735], ACCENT),
        "Marketplace B": ([42, 38, 38, 29], SUCCESS),
        "Supplier CSV": ([89, 82, 98, 82], WARNING),
    }
    min_price, max_price = 20, 780
    for name, (values, color) in series.items():
        points = []
        for idx, value in enumerate(values):
            x = plot[0] + idx * ((plot[2] - plot[0]) / 3)
            y = plot[3] - ((value - min_price) / (max_price - min_price)) * (plot[3] - plot[1])
            points.append((x, y))
        draw.line(points, fill=color, width=4)
        for point in points:
            draw.ellipse((point[0] - 5, point[1] - 5, point[0] + 5, point[1] + 5), fill=color)
    y = 145
    for name, (_, color) in series.items():
        draw.rectangle((840, y, 860, y + 20), fill=color)
        draw.text((870, y - 3), name, font=label_font, fill=TEXT)
        y += 34
    draw.text((160, 535), "Four collection points show price movement and stock risk", font=label_font, fill=MUTED)
    image.save(SCREENSHOTS / "price-history-chart.png")


def draw_top_price_drops_table() -> None:
    image = Image.new("RGB", (1100, 620), BG)
    draw = ImageDraw.Draw(image)
    title_font = font(34, bold=True)
    header_font = font(20, bold=True)
    row_font = font(18)
    draw.text((55, 40), "Top-10 Price Drops", font=title_font, fill=TEXT)
    rounded(draw, (60, 120, 1040, 540), 16, PANEL, "#30363d")
    headers = ["Product", "Source", "Old", "New", "Change"]
    x_positions = [90, 470, 690, 800, 910]
    for header, x in zip(headers, x_positions):
        draw.text((x, 150), header, font=header_font, fill=ACCENT)
    rows = [
        ("CarryPro Laptop Sleeve", "Marketplace B", "38.00", "29.00", "-23.7%"),
        ("Orbit Wireless Earbuds", "Supplier CSV", "98.00", "82.00", "-16.3%"),
        ("AeroBook Pro 14", "Mock API", "1510.00", "1399.00", "-7.4%"),
        ("NovaPhone X1 128GB", "Competitor A", "740.00", "735.00", "-0.7%"),
    ]
    y = 205
    for idx, row in enumerate(rows):
        fill = PANEL_2 if idx % 2 == 0 else PANEL
        draw.rectangle((80, y - 10, 1020, y + 42), fill=fill)
        for value, x in zip(row, x_positions):
            color = DANGER if value.startswith("-") else TEXT
            draw.text((x, y), value, font=row_font, fill=color)
        y += 64
    image.save(SCREENSHOTS / "top-price-drops-table.png")


def main() -> None:
    ensure_dirs()
    draw_banner()
    draw_architecture()
    draw_database_schema()
    draw_telegram_example()
    draw_price_history_chart()
    draw_top_price_drops_table()
    print("Documentation assets generated.")


if __name__ == "__main__":
    main()
