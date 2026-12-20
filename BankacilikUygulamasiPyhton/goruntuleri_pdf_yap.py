"""goruntuler klasorundeki ekran goruntulerini ekran_goruntuleri.pdf yapar.

Kullanim:
    .venv/bin/python goruntuleri_pdf_yap.py

Aciklamalar:
    goruntuler/aciklamalar.txt varsa her satiri sirayyla goruntunun
    altina yazilir. Yoksa her goruntunun altina dosya adi yazilir;
    istersen sonra duzenlersin.
"""
import os
import sys

from fpdf import FPDF

BURASI = os.path.dirname(os.path.abspath(__file__))
GORUNTU_KLASORU = os.path.join(BURASI, "goruntuler")
CIKTI = os.path.join(BURASI, "teslim", "ekran_goruntuleri.pdf")

UZANTILAR = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff")


def main():
    if not os.path.isdir(GORUNTU_KLASORU):
        sys.exit(f"'goruntuler' klasoru yok: {GORUNTU_KLASORU}")

    dosyalar = sorted(f for f in os.listdir(GORUNTU_KLASORU) if f.lower().endswith(UZANTILAR))
    if not dosyalar:
        sys.exit("goruntuler klasorunde goruntu dosyasi bulunamadi.")

    aciklama_yolu = os.path.join(GORUNTU_KLASORU, "aciklamalar.txt")
    aciklamalar = []
    if os.path.exists(aciklama_yolu):
        with open(aciklama_yolu, encoding="utf-8") as f:
            aciklamalar = [satir.strip() for satir in f if satir.strip()]

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_font("Arial", "", "/System/Library/Fonts/Supplemental/Arial.ttf")
    pdf.set_auto_page_break(auto=False)
    pdf.set_title("Ekran Görüntüleri")

    sayfa_genislik = 190
    for i, dosya in enumerate(dosyalar):
        pdf.add_page()
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, f"{i + 1}. Ekran Görüntüsü", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        yol = os.path.join(GORUNTU_KLASORU, dosya)
        try:
            genislik, yukseklik = pdf.image(yol, x=10, y=28, w=sayfa_genislik).size
            tuketilen = yukseklik * sayfa_genislik / genislik
        except Exception:
            pdf.image(yol, x=10, y=28, w=sayfa_genislik)
            from PIL import Image
            with Image.open(yol) as im:
                g, y = im.size
            tuketilen = y * sayfa_genislik / g
        y_aciklama = min(28 + tuketilen + 4, 250)
        pdf.set_xy(10, y_aciklama)
        pdf.set_font("Arial", "", 11)
        aciklama = aciklamalar[i] if i < len(aciklamalar) else os.path.splitext(dosya)[0]
        pdf.multi_cell(sayfa_genislik, 6, "Açıklama: " + aciklama)
        if y_aciklama >= 250:
            print(f"UYARI: {dosya} goruntusu sayfaya sigmadi, aciklama alta tasmis olabilir.")

    pdf.output(CIKTI)
    print(f"OK -> {CIKTI}  ({len(dosyalar)} goruntu)")


if __name__ == "__main__":
    main()
