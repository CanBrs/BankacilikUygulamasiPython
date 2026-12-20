-- ============================================================
-- Bankacilik Sistemi - veritabani.sql
-- SQLite veritabani (banka.db) semasi, ornek veriler ve
-- uygulamanin kullandigi temel sorgular.
-- ============================================================

------------------------------------------------------------
-- 1) TABLO OLUSTURMA (CREATE TABLE)
------------------------------------------------------------

CREATE TABLE IF NOT EXISTS kullanicilar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ad            TEXT NOT NULL,
    soyad         TEXT NOT NULL,
    tc_kimlik_no  TEXT NOT NULL UNIQUE,
    sifre         TEXT NOT NULL,            -- SHA256 hash
    kurtarma_kodu TEXT NOT NULL,            -- SHA256 hash
    bakiye        REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS para_yatirmalari (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_id  INTEGER NOT NULL REFERENCES kullanicilar(id),
    miktar        REAL NOT NULL,
    transfer_byte INTEGER NOT NULL DEFAULT 0,   -- 1 ise bu kayit bir transferin yarisi
    tarih         TEXT NOT NULL                 -- "YYYY-MM-DD HH:MM:SS"
);

CREATE TABLE IF NOT EXISTS para_cekimleri (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_id  INTEGER NOT NULL REFERENCES kullanicilar(id),
    miktar        REAL NOT NULL,
    transfer_byte INTEGER NOT NULL DEFAULT 0,
    tarih         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS para_transferleri (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    gonderen_id INTEGER NOT NULL REFERENCES kullanicilar(id),
    alici_id    INTEGER NOT NULL REFERENCES kullanicilar(id),
    miktar      REAL NOT NULL,
    tarih       TEXT NOT NULL
);

------------------------------------------------------------
-- 2) GORUNUMLER (VIEW)
------------------------------------------------------------

-- Kullanicinin tum islem gecmisini tek listede birlestirir.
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

-- Profil sayfasinda gosterilen temel bilgiler.
CREATE VIEW IF NOT EXISTS profil_view AS
    SELECT tc_kimlik_no, ad, soyad, bakiye
      FROM kullanicilar;

------------------------------------------------------------
-- 3) ORNEK VERI (INSERT)
-- Not: sifre ve kurtarma_kodu SHA256 hash olarak saklanir.
--      Ornek sifre "123456" -> sha256 = 8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92
------------------------------------------------------------

INSERT INTO kullanicilar (ad, soyad, tc_kimlik_no, sifre, kurtarma_kodu, bakiye) VALUES
('Ali',    'Yilmaz', '11111111111', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 5000.0),
('Ayse',   'Demir',  '22222222222', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2500.0);

INSERT INTO para_yatirmalari (kullanici_id, miktar, transfer_byte, tarih) VALUES
(1, 5000.0, 0, '2026-12-15 10:30:00');

INSERT INTO para_cekimleri (kullanici_id, miktar, transfer_byte, tarih) VALUES
(1, 500.0, 0, '2026-12-16 12:00:00');

INSERT INTO para_transferleri (gonderen_id, alici_id, miktar, tarih) VALUES
(1, 2, 750.0, '2026-12-17 09:15:00');

------------------------------------------------------------
-- 4) UYGULAMANIN KULLANDIGI TEMEL SORGULAR
------------------------------------------------------------

-- Giris dogrulama (db.giris_yap):
SELECT id FROM kullanicilar
 WHERE tc_kimlik_no = '11111111111'
   AND sifre = '<sha256(girilen_sifre)>';

-- Profil bilgisi (db.profil_bilgi):
SELECT tc_kimlik_no, ad, soyad, bakiye
  FROM profil_view
 WHERE tc_kimlik_no = '11111111111';

-- Islem gecmisi (db.islem_gecmisi):
SELECT islem_turu, miktar, tarih
  FROM islemler_view
 WHERE kullanici_id = 1
 ORDER BY tarih DESC;

-- Para yatirma (db.para_yatir):
UPDATE kullanicilar SET bakiye = bakiye + 1000.0 WHERE id = 1;
INSERT INTO para_yatirmalari (kullanici_id, miktar, transfer_byte, tarih)
VALUES (1, 1000.0, 0, '2026-12-18 14:00:00');

-- Para cekme (db.para_cek):
UPDATE kullanicilar SET bakiye = bakiye - 500.0 WHERE id = 1;
INSERT INTO para_cekimleri (kullanici_id, miktar, transfer_byte, tarih)
VALUES (1, 500.0, 0, '2026-12-18 15:00:00');

-- Para gonderme (db.para_gonder): alici TC'den bulunur, bakiyeler guncellenir,
-- hem cekim hem yatirma kaydi (transfer_byte = 1) ve transfer kaydi olusturulur.
SELECT id FROM kullanicilar WHERE tc_kimlik_no = '22222222222';
UPDATE kullanicilar SET bakiye = bakiye - 750.0 WHERE id = 1;
UPDATE kullanicilar SET bakiye = bakiye + 750.0 WHERE id = 2;
INSERT INTO para_cekimleri  (kullanici_id, miktar, transfer_byte, tarih) VALUES (1, 750.0, 1, '2026-12-18 16:00:00');
INSERT INTO para_yatirmalari (kullanici_id, miktar, transfer_byte, tarih) VALUES (2, 750.0, 1, '2026-12-18 16:00:00');
INSERT INTO para_transferleri (gonderen_id, alici_id, miktar, tarih) VALUES (1, 2, 750.0, '2026-12-18 16:00:00');

-- Sifre degistirme (db.sifre_degistir):
UPDATE kullanicilar SET sifre = '<sha256(yeni_sifre)>' WHERE id = 1;

-- Isim degistirme (db.isim_degistir):
UPDATE kullanicilar SET ad = 'Alihan' WHERE id = 1;

-- Hesap kurtarma (db.hesap_kurtar):
UPDATE kullanicilar
   SET sifre = '<sha256(yeni_sifre)>', kurtarma_kodu = '<sha256(yeni_kod)>'
 WHERE tc_kimlik_no = '11111111111'
   AND kurtarma_kodu = '<sha256(eski_kod)>';

-- Hesap kapama (db.hesabi_kapat): once bakiye kontrolu, sonra kayitlar silinir.
DELETE FROM para_yatirmalari  WHERE kullanici_id = 1;
DELETE FROM para_cekimleri    WHERE kullanici_id = 1;
DELETE FROM para_transferleri WHERE gonderen_id = 1 OR alici_id = 1;
DELETE FROM kullanicilar      WHERE id = 1;
