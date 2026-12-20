import sqlite3
import hashlib
from datetime import datetime

DB_ADI = "banka.db"
ISLEM_LIMITI = 100_000.0
BAKIYE_LIMITI = 1_000_000.0


def _baglanti():
    return sqlite3.connect(DB_ADI)


def _sifrele(metin):
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()


def _tarih():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _miktar_donustur(metin):
    try:
        miktar = float(str(metin).strip().replace(",", "."))
    except ValueError:
        return None
    return round(miktar, 2)


def veritabani_hazirla():
    with _baglanti() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ad TEXT NOT NULL,
                soyad TEXT NOT NULL,
                tc_kimlik_no TEXT NOT NULL UNIQUE,
                sifre TEXT NOT NULL,
                kurtarma_kodu TEXT NOT NULL,
                bakiye REAL NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS para_yatirmalari (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici_id INTEGER NOT NULL REFERENCES kullanicilar(id),
                miktar REAL NOT NULL,
                transfer_byte INTEGER NOT NULL DEFAULT 0,
                tarih TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS para_cekimleri (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kullanici_id INTEGER NOT NULL REFERENCES kullanicilar(id),
                miktar REAL NOT NULL,
                transfer_byte INTEGER NOT NULL DEFAULT 0,
                tarih TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS para_transferleri (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gonderen_id INTEGER NOT NULL REFERENCES kullanicilar(id),
                alici_id INTEGER NOT NULL REFERENCES kullanicilar(id),
                miktar REAL NOT NULL,
                tarih TEXT NOT NULL
            );

            CREATE VIEW IF NOT EXISTS islemler_view AS
                SELECT y.kullanici_id AS kullanici_id,
                       'Para Yatırma' AS islem_turu,
                       y.miktar AS miktar,
                       y.tarih AS tarih
                  FROM para_yatirmalari y
                 WHERE y.transfer_byte = 0
                UNION ALL
                SELECT c.kullanici_id,
                       'Para Çekme',
                       c.miktar,
                       c.tarih
                  FROM para_cekimleri c
                 WHERE c.transfer_byte = 0
                UNION ALL
                SELECT t.gonderen_id,
                       'Para Gönderme (Giden)',
                       t.miktar,
                       t.tarih
                  FROM para_transferleri t
                UNION ALL
                SELECT t.alici_id,
                       'Para Gönderme (Gelen)',
                       t.miktar,
                       t.tarih
                  FROM para_transferleri t;

            CREATE VIEW IF NOT EXISTS profil_view AS
                SELECT tc_kimlik_no, ad, soyad, bakiye
                  FROM kullanicilar;
        """)


def kayit_ol(ad, soyad, tc, sifre, kurtarma_kodu):
    ad = ad.strip()
    soyad = soyad.strip()
    tc = tc.strip()
    sifre = sifre.strip()
    kurtarma_kodu = kurtarma_kodu.strip()
    if not ad or not soyad:
        return False, "Ad ve soyad boş olamaz."
    if len(tc) != 11 or not tc.isdigit():
        return False, "TC kimlik numarası 11 haneli bir sayı olmalı."
    if len(sifre) != 6 or not sifre.isdigit():
        return False, "Şifre 6 haneli bir sayı olmalı."
    if not kurtarma_kodu:
        return False, "Kurtarma kodu boş olamaz."
    with _baglanti() as con:
        var_mi = con.execute(
            "SELECT 1 FROM kullanicilar WHERE tc_kimlik_no = ?", (tc,)
        ).fetchone()
        if var_mi:
            return False, "Bu TC kimlik numarası ile kayıtlı bir kullanıcı var."
        con.execute(
            "INSERT INTO kullanicilar (ad, soyad, tc_kimlik_no, sifre, kurtarma_kodu, bakiye) "
            "VALUES (?, ?, ?, ?, ?, 0)",
            (ad, soyad, tc, _sifrele(sifre), _sifrele(kurtarma_kodu)),
        )
    return True, "Kayıt başarılı. Şimdi giriş yapabilirsiniz."


def giris_yap(tc, sifre):
    with _baglanti() as con:
        satir = con.execute(
            "SELECT id FROM kullanicilar WHERE tc_kimlik_no = ? AND sifre = ?",
            (tc.strip(), _sifrele(sifre.strip())),
        ).fetchone()
    return satir[0] if satir else None


def hesap_kurtar(tc, kurtarma_kodu, yeni_sifre, yeni_sifre_tekrar, yeni_kurtarma):
    tc = tc.strip()
    yeni_sifre = yeni_sifre.strip()
    yeni_sifre_tekrar = yeni_sifre_tekrar.strip()
    yeni_kurtarma = yeni_kurtarma.strip()
    if len(yeni_sifre) != 6 or not yeni_sifre.isdigit():
        return False, "Yeni şifre 6 haneli bir sayı olmalı."
    if yeni_sifre != yeni_sifre_tekrar:
        return False, "Yeni şifre girişleri birbiriyle aynı değil."
    if not yeni_kurtarma:
        return False, "Yeni kurtarma kodu boş olamaz."
    with _baglanti() as con:
        satir = con.execute(
            "SELECT id, kurtarma_kodu FROM kullanicilar WHERE tc_kimlik_no = ?", (tc,)
        ).fetchone()
        if not satir or satir[1] != _sifrele(kurtarma_kodu.strip()):
            return False, "TC kimlik no veya kurtarma kodu hatalı."
        con.execute(
            "UPDATE kullanicilar SET sifre = ?, kurtarma_kodu = ? WHERE id = ?",
            (_sifrele(yeni_sifre), _sifrele(yeni_kurtarma), satir[0]),
        )
    return True, "Hesabınız kurtarıldı. Yeni bilgilerinizle giriş yapabilirsiniz."


def bakiye_getir(kullanici_id):
    with _baglanti() as con:
        satir = con.execute(
            "SELECT bakiye FROM kullanicilar WHERE id = ?", (kullanici_id,)
        ).fetchone()
    return satir[0] if satir else None


def para_yatir(kullanici_id, miktar_metin):
    miktar = _miktar_donustur(miktar_metin)
    if miktar is None or miktar <= 0:
        return False, "Miktar 0'dan büyük bir sayı olmalı."
    if miktar > ISLEM_LIMITI:
        return False, "Tek işlemde en fazla 100.000 TL yatırılabilir."
    with _baglanti() as con:
        satir = con.execute(
            "SELECT bakiye FROM kullanicilar WHERE id = ?", (kullanici_id,)
        ).fetchone()
        if not satir:
            return False, "Kullanıcı bulunamadı."
        if satir[0] + miktar > BAKIYE_LIMITI:
            kalan = BAKIYE_LIMITI - satir[0]
            return False, (
                "İşlem bakiyeyi 1.000.000 TL limitinin üzerine çıkarıyor. "
                f"Üst sınıra kalan: {kalan:.2f} TL"
            )
        con.execute(
            "UPDATE kullanicilar SET bakiye = bakiye + ? WHERE id = ?",
            (miktar, kullanici_id),
        )
        con.execute(
            "INSERT INTO para_yatirmalari (kullanici_id, miktar, transfer_byte, tarih) "
            "VALUES (?, ?, 0, ?)",
            (kullanici_id, miktar, _tarih()),
        )
    return True, f"{miktar:.2f} TL hesabınıza yatırıldı."


def para_cek(kullanici_id, miktar_metin):
    miktar = _miktar_donustur(miktar_metin)
    if miktar is None or miktar <= 0:
        return False, "Miktar 0'dan büyük bir sayı olmalı."
    if miktar > ISLEM_LIMITI:
        return False, "Tek işlemde en fazla 100.000 TL çekilebilir."
    with _baglanti() as con:
        satir = con.execute(
            "SELECT bakiye FROM kullanicilar WHERE id = ?", (kullanici_id,)
        ).fetchone()
        if not satir:
            return False, "Kullanıcı bulunamadı."
        if miktar > satir[0]:
            return False, "Yetersiz bakiye."
        con.execute(
            "UPDATE kullanicilar SET bakiye = bakiye - ? WHERE id = ?",
            (miktar, kullanici_id),
        )
        con.execute(
            "INSERT INTO para_cekimleri (kullanici_id, miktar, transfer_byte, tarih) "
            "VALUES (?, ?, 0, ?)",
            (kullanici_id, miktar, _tarih()),
        )
    return True, f"{miktar:.2f} TL hesabınızdan çekildi."


def para_gonder(gonderen_id, alici_tc, miktar_metin):
    miktar = _miktar_donustur(miktar_metin)
    alici_tc = alici_tc.strip()
    if miktar is None or miktar <= 0:
        return False, "Miktar 0'dan büyük bir sayı olmalı."
    if miktar > ISLEM_LIMITI:
        return False, "Tek işlemde en fazla 100.000 TL gönderilebilir."
    with _baglanti() as con:
        alici = con.execute(
            "SELECT id FROM kullanicilar WHERE tc_kimlik_no = ?", (alici_tc,)
        ).fetchone()
        if not alici:
            return False, "Alıcı TC kimlik numarası bulunamadı."
        alici_id = alici[0]
        if alici_id == gonderen_id:
            return False, "Kendinize para gönderemezsiniz."
        satir = con.execute(
            "SELECT bakiye FROM kullanicilar WHERE id = ?", (gonderen_id,)
        ).fetchone()
        if miktar > satir[0]:
            return False, "Yetersiz bakiye."
        tarih = _tarih()
        con.execute(
            "UPDATE kullanicilar SET bakiye = bakiye - ? WHERE id = ?",
            (miktar, gonderen_id),
        )
        con.execute(
            "UPDATE kullanicilar SET bakiye = bakiye + ? WHERE id = ?",
            (miktar, alici_id),
        )
        con.execute(
            "INSERT INTO para_cekimleri (kullanici_id, miktar, transfer_byte, tarih) "
            "VALUES (?, ?, 1, ?)",
            (gonderen_id, miktar, tarih),
        )
        con.execute(
            "INSERT INTO para_yatirmalari (kullanici_id, miktar, transfer_byte, tarih) "
            "VALUES (?, ?, 1, ?)",
            (alici_id, miktar, tarih),
        )
        con.execute(
            "INSERT INTO para_transferleri (gonderen_id, alici_id, miktar, tarih) "
            "VALUES (?, ?, ?, ?)",
            (gonderen_id, alici_id, miktar, tarih),
        )
    return True, f"{miktar:.2f} TL {alici_tc} numarasına gönderildi."


def islem_gecmisi(kullanici_id):
    with _baglanti() as con:
        satirlar = con.execute(
            "SELECT islem_turu, miktar, tarih FROM islemler_view "
            "WHERE kullanici_id = ? ORDER BY tarih DESC",
            (kullanici_id,),
        ).fetchall()
    return satirlar


def profil_bilgi(tc):
    with _baglanti() as con:
        satir = con.execute(
            "SELECT tc_kimlik_no, ad, soyad, bakiye FROM profil_view WHERE tc_kimlik_no = ?",
            (tc,),
        ).fetchone()
    return satir


def sifre_degistir(kullanici_id, mevcut_sifre, yeni_sifre, yeni_sifre_tekrar):
    mevcut_sifre = mevcut_sifre.strip()
    yeni_sifre = yeni_sifre.strip()
    yeni_sifre_tekrar = yeni_sifre_tekrar.strip()
    with _baglanti() as con:
        satir = con.execute(
            "SELECT sifre FROM kullanicilar WHERE id = ?", (kullanici_id,)
        ).fetchone()
        if not satir:
            return False, "Kullanıcı bulunamadı."
        if satir[0] != _sifrele(mevcut_sifre):
            return False, "Mevcut şifre hatalı."
        if len(yeni_sifre) != 6 or not yeni_sifre.isdigit():
            return False, "Yeni şifre 6 haneli bir sayı olmalı."
        if yeni_sifre != yeni_sifre_tekrar:
            return False, "Yeni şifre girişleri birbiriyle aynı değil."
        con.execute(
            "UPDATE kullanicilar SET sifre = ? WHERE id = ?",
            (_sifrele(yeni_sifre), kullanici_id),
        )
    return True, "Şifreniz değiştirildi."


def isim_degistir(kullanici_id, mevcut_ad, yeni_ad):
    yeni_ad = yeni_ad.strip()
    with _baglanti() as con:
        satir = con.execute(
            "SELECT ad FROM kullanicilar WHERE id = ?", (kullanici_id,)
        ).fetchone()
        if not satir:
            return False, "Kullanıcı bulunamadı."
        if satir[0] != mevcut_ad.strip():
            return False, "Mevcut ad hatalı."
        if len(yeni_ad) <= 3:
            return False, "Yeni ad 3 harften uzun olmalı."
        con.execute(
            "UPDATE kullanicilar SET ad = ? WHERE id = ?", (yeni_ad, kullanici_id)
        )
    return True, "Adınız değiştirildi."


def hesabi_kapat(kullanici_id, sifre, kurtarma_kodu):
    with _baglanti() as con:
        satir = con.execute(
            "SELECT sifre, kurtarma_kodu, bakiye FROM kullanicilar WHERE id = ?",
            (kullanici_id,),
        ).fetchone()
        if not satir:
            return False, "Kullanıcı bulunamadı."
        if satir[0] != _sifrele(sifre.strip()) or satir[1] != _sifrele(kurtarma_kodu.strip()):
            return False, "Şifre veya kurtarma kodu hatalı."
        if round(satir[2], 2) != 0:
            return False, "Hesabı kapatmak için bakiyenizin sıfır olması gerekir."
        con.execute("DELETE FROM para_yatirmalari WHERE kullanici_id = ?", (kullanici_id,))
        con.execute("DELETE FROM para_cekimleri WHERE kullanici_id = ?", (kullanici_id,))
        con.execute(
            "DELETE FROM para_transferleri WHERE gonderen_id = ? OR alici_id = ?",
            (kullanici_id, kullanici_id),
        )
        con.execute("DELETE FROM kullanicilar WHERE id = ?", (kullanici_id,))
    return True, "Hesabınız kapatıldı."
