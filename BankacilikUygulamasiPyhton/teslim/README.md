# Bankacılık Sistemi

Tkinter tabanlı, SQLite veritabanı kullanan bir masaüstü bankacılık uygulaması. Kullanıcılar sisteme kayıt olabilir, giriş yapabilir; para yatırma, para çekme, kullanıcılar arası havale (para gönderme), şifre/isim değiştirme, hesap kurtarma ve hesap kapatma işlemlerini gerçekleştirebilir.

## Grup Üyeleri ve Görev Dağılımı

| Üye | GitHub Kullanıcı Adı | Görev |
|-----|----------------------|-------|
| Can Barış | [@kullanici_adi] | [Örn: `main.py` — GUI (giriş/kayıt/kurtarma sayfaları)] |
| Berkay Vardar | [@kullanici_adi] | [Örn: `main.py` — GUI (işlem/profil sayfaları)] |
| İbrahim Murat Turabi | [@kullanici_adi] | [Örn: `db.py` — veritabanı katmanı, `veritabani.sql`] |



## Projenin Amacı

Bu proje, Python programlama dersi kapsamında; sınıflar, kalıtım, dosya/veritabanı işlemleri ve GUI programlama konularını uygulamalı olarak kullanmak amacıyla geliştirilmiştir. Gerçek hayattaki basit bankacılık işlemlerini (yatırma, çekme, havale) kural tabanlı olarak (işlem limiti 100.000 TL, bakiye üst limiti 1.000.000 TL) simüle eder.

## Kullanılan GUI Modülü ve Veri Tabanı

- **GUI:** Tkinter (`ttk` bileşenleri, çoklu sayfa yapısı: `GirisSayfasi`, `IslemSayfasi`, `ProfilSayfasi`)
- **Veri Tabanı:** SQLite (`banka.db`) — `kullanicilar`, `para_yatirmalari`, `para_cekimleri`, `para_transferleri` tabloları ve `islemler_view`, `profil_view` görünümleri
- Şifreler ve kurtarma kodları **SHA256** ile hash'lenerek saklanır.

## Kurulum / Çalıştırma Adımları

1. Python 3.x kurulu olmalıdır (harici paket gerekmez, tüm bağımlılıklar standart kütüphanededir).
2. Projeyi klonlayın veya `kod/` klasörünü indirin.
3. Proje klasöründe şu komutu çalıştırın:

   ```bash
   python main.py
   ```

   (macOS/Linux için: `python3 main.py`)
4. Uygulama açıldığında "Kayıt Ol" sekmesinden yeni hesap oluşturup giriş yapabilirsiniz.

## GitHub Depo Bağlantısı

> **Doldurulacak:** https://github.com/[kullanici]/[repo-adi]

## Yapay Zekâ Kullanım Beyanı

> **Doldurulacak:** Örnek format:
>
> Bu projede yapay zekâ araçları yalnızca [şu bölümlerde] kullanılmıştır: ... Kodun ... kısmı AI desteğiyle yazılmış/geliştirilmiştir, ... kısımları tamamen grup üyeleri tarafından yazılmıştır. / Bu projede yapay zekâ aracı kullanılmamıştır.
