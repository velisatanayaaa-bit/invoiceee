"""
Samudra Aquaterra - Bot Invoice Telegram
==========================================
Bot ini menerima pesan teks berformat tertentu di Telegram, menghitung
subtotal & total otomatis, lalu membalas dengan PDF invoice yang sudah
diformat sesuai desain Samudra Aquaterra.

Format pesan yang harus dikirim user:

    Buyer: Teow Hap
    Kirim: Malaysia - Lumut
    Tanggal: 26/06/2026
    Barang: Pari Minyak, 52kg, RM17
    Barang: Ketam, 23kg, RM33

Baris "Tanggal:" boleh dikosongkan (otomatis pakai tanggal hari ini).
"""

import os
import re
import logging
from datetime import datetime
from io import BytesIO

from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from weasyprint import HTML

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "invoice_template.html")

with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
    TEMPLATE_HTML = f.read()

CONTOH_FORMAT = (
    "Format pesan tidak dikenali.\n\n"
    "Pastikan ada baris 'Buyer:' dan minimal 1 baris 'Barang:'.\n\n"
    "Contoh format yang benar:\n"
    "Buyer: Nama Pembeli\n"
    "Kirim: Cara pengiriman\n"
    "Tanggal: 26/06/2026\n"
    "Barang: Nama Ikan, 10kg, RM20\n"
    "Barang: Nama Ikan Lain, 5kg, RM30"
)


# ---------------------------------------------------------------------------
# Parsing pesan
# ---------------------------------------------------------------------------
def parse_message(text: str):
    """Parse pesan format Buyer:/Kirim:/Tanggal:/Barang: jadi data terstruktur."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    buyer = ""
    delivery = ""
    date_str = ""
    items = []

    for line in lines:
        lower = line.lower()
        if lower.startswith("buyer:"):
            buyer = line.split(":", 1)[1].strip()
        elif lower.startswith("kirim:"):
            delivery = line.split(":", 1)[1].strip()
        elif lower.startswith("tanggal:"):
            date_str = line.split(":", 1)[1].strip()
        elif lower.startswith("barang:"):
            rest = line.split(":", 1)[1].strip()
            parts = [p.strip() for p in rest.split(",")]
            if len(parts) >= 3:
                name = parts[0]
                qty_match = re.search(r"([\d.]+)", parts[1])
                rate_match = re.search(r"([\d.]+)", parts[2])
                qty = float(qty_match.group(1)) if qty_match else 0.0
                rate = float(rate_match.group(1)) if rate_match else 0.0
                items.append({
                    "name": name,
                    "qty": qty,
                    "rate": rate,
                    "total": round(qty * rate, 2),
                })

    if not date_str:
        date_str = datetime.now().strftime("%d/%m/%Y")

    # invoice date code YYYYMMDD dari date_str (DD/MM/YYYY)
    try:
        dd, mm, yyyy = date_str.split("/")
        invoice_date_code = f"{yyyy}{mm}{dd}"
    except ValueError:
        invoice_date_code = datetime.now().strftime("%Y%m%d")

    grand_total = round(sum(it["total"] for it in items), 2)

    is_valid = bool(buyer) and len(items) > 0

    return {
        "buyer": buyer,
        "delivery": delivery,
        "date_str": date_str,
        "invoice_date_code": invoice_date_code,
        "items": items,
        "grand_total": grand_total,
        "is_valid": is_valid,
    }


def fmt_num(n: float) -> str:
    """Format angka tanpa .0 trailing kalau bulat, tapi simpan desimal kalau ada."""
    rounded = round(n, 2)
    if rounded == int(rounded):
        return str(int(rounded))
    return str(rounded)


def render_invoice_html(data: dict) -> str:
    """Isi template HTML dengan data invoice."""
    rows = ""
    for it in data["items"]:
        rows += (
            f'<tr><td>{it["name"]}</td>'
            f'<td class="num">{fmt_num(it["qty"])} kg</td>'
            f'<td class="num">RM {fmt_num(it["rate"])}</td>'
            f'<td class="num">RM {fmt_num(it["total"])}</td></tr>\n'
        )

    html = TEMPLATE_HTML
    html = html.replace("{{INVOICE_DATE_CODE}}", data["invoice_date_code"])
    html = html.replace("{{INVOICE_DATE}}", data["date_str"])
    html = html.replace("{{BUYER_NAME}}", data["buyer"])
    html = html.replace("{{DELIVERY_METHOD}}", data["delivery"])
    html = html.replace("{{ITEM_ROWS}}", rows)
    html = html.replace("{{GRAND_TOTAL}}", fmt_num(data["grand_total"]))
    return html


def html_to_pdf_bytes(html: str) -> bytes:
    """Convert HTML string ke PDF bytes pakai WeasyPrint (tanpa dependensi eksternal)."""
    pdf_io = BytesIO()
    HTML(string=html).write_pdf(pdf_io)
    return pdf_io.getvalue()


# ---------------------------------------------------------------------------
# Handler Telegram
# ---------------------------------------------------------------------------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    data = parse_message(text)

    if not data["is_valid"]:
        await update.message.reply_text(CONTOH_FORMAT)
        return

    try:
        html = render_invoice_html(data)
        pdf_bytes = html_to_pdf_bytes(html)
        invoice_no = f"SAT-{data['invoice_date_code']}-12"

        await update.message.reply_document(
            document=BytesIO(pdf_bytes),
            filename=f"{invoice_no}.pdf",
            caption=f"Invoice {invoice_no} untuk {data['buyer']} — Total RM {fmt_num(data['grand_total'])}",
        )
    except Exception as e:
        logger.exception("Gagal membuat invoice")
        await update.message.reply_text(
            f"Maaf, terjadi error saat membuat invoice: {e}"
        )


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo! Kirim data invoice dengan format:\n\n" + CONTOH_FORMAT
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    if not BOT_TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN belum diset. Set environment variable ini "
            "dengan token dari @BotFather."
        )

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.COMMAND, handle_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot Samudra Aquaterra Invoice berjalan...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
