import tkinter as tk
from tkinter import ttk, messagebox

import db

def tl_format(sayi):
    metin = f"{sayi:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{metin} TL"


def tarih_format(iso):
    tarih, saat = iso.split(" ")
    yil, ay, gun = tarih.split("-")
    return f"{gun}.{ay}.{yil} {saat}"


class BankaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bankacılık Sistemi")
        ekran_genislik = self.winfo_screenwidth()
        ekran_yukseklik = self.winfo_screenheight()
        genislik = 760
        yukseklik = min(860, ekran_yukseklik - 120)
        x = (ekran_genislik - genislik) // 2
        y = max(0, (ekran_yukseklik - yukseklik) // 2 - 30)
        self.geometry(f"{genislik}x{yukseklik}+{x}+{y}")
        self.minsize(680, 560)
        self.resizable(True, True)
        self.kullanici = None

        db.veritabani_hazirla()

        kapsayici = ttk.Frame(self, padding=10)
        kapsayici.pack(fill="both", expand=True)
        kapsayici.rowconfigure(0, weight=1)
        kapsayici.columnconfigure(0, weight=1)

        self.sayfalar = {}
        for Sinif in (GirisSayfasi, IslemSayfasi, ProfilSayfasi):
            sayfa = Sinif(kapsayici, self)
            sayfa.grid(row=0, column=0, sticky="nsew")
            self.sayfalar[Sinif.AD] = sayfa

        self.sayfa_goster("giris")

    def sayfa_goster(self, ad):
        sayfa = self.sayfalar[ad]
        sayfa.yenile()
        sayfa.tkraise()

    def giris_yapildi(self, kullanici_id, tc):
        self.kullanici = {"id": kullanici_id, "tc": tc}
        self.sayfa_goster("islem")

    def cikis_yapildi(self):
        self.kullanici = None
        self.sayfa_goster("giris")


class GirisSayfasi(ttk.Frame):
    AD = "giris"

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, padding=20)
        self.app = app

        ttk.Label(
            self, text="Bankacılık Sistemi", font=("Helvetica", 20, "bold")
        ).pack(pady=(0, 15))

        secim = ttk.Frame(self)
        secim.pack(pady=(0, 12))
        ttk.Button(secim, text="Giriş Yap", command=lambda: self.form_goster("giris")).pack(side="left", padx=4)
        ttk.Button(secim, text="Kayıt Ol", command=lambda: self.form_goster("kayit")).pack(side="left", padx=4)
        ttk.Button(secim, text="Hesap Kurtarma", command=lambda: self.form_goster("kurtarma")).pack(side="left", padx=4)

        self.giris_formu = self._giris_formu()
        self.kayit_formu = self._kayit_formu()
        self.kurtarma_formu = self._kurtarma_formu()
        self.form_goster("giris")

    def _alan(self, cerceve, satir, etiket, goster=None):
        ttk.Label(cerceve, text=etiket).grid(row=satir, column=0, sticky="w", pady=4, padx=(0, 12))
        alan = ttk.Entry(cerceve, show=goster, width=28)
        alan.grid(row=satir, column=1, sticky="ew", pady=4)
        return alan

    def _giris_formu(self):
        cerceve = ttk.LabelFrame(self, text="Giriş Yap", padding=15)
        self.giris_tc = self._alan(cerceve, 0, "TC Kimlik No")
        self.giris_sifre = self._alan(cerceve, 1, "Şifre", goster="*")
        ttk.Button(cerceve, text="Giriş Yap", command=self._giris).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )
        return cerceve

    def _kayit_formu(self):
        cerceve = ttk.LabelFrame(self, text="Kayıt Ol", padding=15)
        self.kayit_ad = self._alan(cerceve, 0, "Ad")
        self.kayit_soyad = self._alan(cerceve, 1, "Soyad")
        self.kayit_tc = self._alan(cerceve, 2, "TC Kimlik No")
        self.kayit_sifre = self._alan(cerceve, 3, "Şifre (6 hane)", goster="*")
        self.kayit_kurtarma = self._alan(cerceve, 4, "Kurtarma Kodu")
        ttk.Button(cerceve, text="Kayıt Ol", command=self._kayit_ol).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )
        return cerceve

    def _kurtarma_formu(self):
        cerceve = ttk.LabelFrame(self, text="Hesap Kurtarma", padding=15)
        self.kurtarma_tc = self._alan(cerceve, 0, "TC Kimlik No")
        self.kurtarma_kodu = self._alan(cerceve, 1, "Kurtarma Kodu")
        self.kurtarma_yeni_sifre = self._alan(cerceve, 2, "Yeni Şifre (6 hane)", goster="*")
        self.kurtarma_yeni_sifre_tekrar = self._alan(cerceve, 3, "Yeni Şifre (Tekrar)", goster="*")
        self.kurtarma_yeni_kod = self._alan(cerceve, 4, "Yeni Kurtarma Kodu")
        ttk.Button(cerceve, text="Hesabı Kurtar", command=self._hesap_kurtar).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )
        return cerceve

    def form_goster(self, ad):
        for cerceve in (self.giris_formu, self.kayit_formu, self.kurtarma_formu):
            cerceve.pack_forget()
        {"giris": self.giris_formu, "kayit": self.kayit_formu, "kurtarma": self.kurtarma_formu}[ad].pack()

    def _form_temizle(self, cerceve):
        for cocuk in cerceve.winfo_children():
            if isinstance(cocuk, ttk.Entry):
                cocuk.delete(0, tk.END)

    def yenile(self):
        self._form_temizle(self.giris_formu)
        self._form_temizle(self.kayit_formu)
        self._form_temizle(self.kurtarma_formu)
        self.form_goster("giris")

    def form_sifirla(self):
        self.yenile()

    def _giris(self):
        tc = self.giris_tc.get().strip()
        sifre = self.giris_sifre.get().strip()
        if not tc or not sifre:
            messagebox.showwarning("Uyarı", "TC kimlik no ve şifre boş olamaz.")
            return
        kullanici_id = db.giris_yap(tc, sifre)
        if kullanici_id is None:
            messagebox.showerror("Hata", "TC kimlik no veya şifre hatalı.")
            return
        self.app.giris_yapildi(kullanici_id, tc)

    def _kayit_ol(self):
        basarili, mesaj = db.kayit_ol(
            self.kayit_ad.get(),
            self.kayit_soyad.get(),
            self.kayit_tc.get(),
            self.kayit_sifre.get(),
            self.kayit_kurtarma.get(),
        )
        if basarili:
            messagebox.showinfo("Başarılı", mesaj)
            self.yenile()
        else:
            messagebox.showerror("Hata", mesaj)

    def _hesap_kurtar(self):
        alanlar = (
            self.kurtarma_tc.get(),
            self.kurtarma_kodu.get(),
            self.kurtarma_yeni_sifre.get(),
            self.kurtarma_yeni_sifre_tekrar.get(),
            self.kurtarma_yeni_kod.get(),
        )
        if any(not alan.strip() for alan in alanlar):
            messagebox.showwarning("Uyarı", "Tüm alanlar doldurulmalıdır.")
            return
        basarili, mesaj = db.hesap_kurtar(
            self.kurtarma_tc.get(),
            self.kurtarma_kodu.get(),
            self.kurtarma_yeni_sifre.get(),
            self.kurtarma_yeni_sifre_tekrar.get(),
            self.kurtarma_yeni_kod.get(),
        )
        if basarili:
            messagebox.showinfo("Başarılı", mesaj)
            self.yenile()
        else:
            messagebox.showerror("Hata", mesaj)


class IslemSayfasi(ttk.Frame):
    AD = "islem"

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, padding=15)
        self.app = app

        ust = ttk.Frame(self)
        ust.pack(fill="x")
        self.hosgeldin = ttk.Label(ust, text="", font=("Helvetica", 13, "bold"))
        self.hosgeldin.pack(side="left")
        self.bakiye_etiket = ttk.Label(ust, text="", font=("Helvetica", 13, "bold"))
        self.bakiye_etiket.pack(side="right")

        gecmis_cerceve = ttk.LabelFrame(self, text="İşlem Geçmişi", padding=10)
        gecmis_cerceve.pack(fill="both", expand=True, pady=10)
        self.gecmis = ttk.Treeview(
            gecmis_cerceve, columns=("tarih", "tur", "miktar"), show="headings", height=9
        )
        self.gecmis.heading("tarih", text="Tarih")
        self.gecmis.heading("tur", text="İşlem Türü")
        self.gecmis.heading("miktar", text="Miktar")
        self.gecmis.column("tarih", width=180, anchor="center")
        self.gecmis.column("tur", width=220)
        self.gecmis.column("miktar", width=140, anchor="e")
        kaydirma = ttk.Scrollbar(gecmis_cerceve, orient="vertical", command=self.gecmis.yview)
        self.gecmis.configure(yscrollcommand=kaydirma.set)
        self.gecmis.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")

        islem = ttk.LabelFrame(self, text="İşlemler", padding=10)
        islem.pack(fill="x")
        ttk.Label(islem, text="Miktar (TL):").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.miktar = ttk.Entry(islem, width=18)
        self.miktar.grid(row=0, column=1, sticky="w")
        ttk.Button(islem, text="Para Yatır", command=self._para_yatir).grid(row=0, column=2, padx=(10, 0))
        ttk.Button(islem, text="Para Çek", command=self._para_cek).grid(row=0, column=3, padx=(10, 0))
        ttk.Label(islem, text="Alıcı TC:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=(10, 0))
        self.alici_tc = ttk.Entry(islem, width=18)
        self.alici_tc.grid(row=1, column=1, sticky="w", pady=(10, 0))
        ttk.Button(islem, text="Para Gönder", command=self._para_gonder).grid(row=1, column=2, padx=(10, 0), pady=(10, 0))

        alt = ttk.Frame(self)
        alt.pack(fill="x", pady=(10, 0))
        ttk.Button(alt, text="Profil", command=lambda: self.app.sayfa_goster("profil")).pack(side="left")
        ttk.Button(alt, text="Çıkış Yap", command=self._cikis).pack(side="right")

    def yenile(self):
        bilgi = db.profil_bilgi(self.app.kullanici["tc"])
        self.hosgeldin.config(text=f"Hoş geldiniz, {bilgi[1]} {bilgi[2]}")
        self.bakiye_etiket.config(text=f"Bakiye: {tl_format(bilgi[3])}")
        self.gecmis.delete(*self.gecmis.get_children())
        for tur, miktar, tarih in db.islem_gecmisi(self.app.kullanici["id"]):
            self.gecmis.insert("", "end", values=(tarih_format(tarih), tur, tl_format(miktar)))
        self.miktar.delete(0, tk.END)
        self.alici_tc.delete(0, tk.END)

    def _sonuc_goster(self, sonuc):
        basarili, mesaj = sonuc
        if basarili:
            messagebox.showinfo("Başarılı", mesaj)
        else:
            messagebox.showerror("Hata", mesaj)
        self.yenile()

    def _para_yatir(self):
        self._sonuc_goster(db.para_yatir(self.app.kullanici["id"], self.miktar.get()))

    def _para_cek(self):
        self._sonuc_goster(db.para_cek(self.app.kullanici["id"], self.miktar.get()))

    def _para_gonder(self):
        self._sonuc_goster(
            db.para_gonder(self.app.kullanici["id"], self.alici_tc.get(), self.miktar.get())
        )

    def _cikis(self):
        self.app.cikis_yapildi()


class ProfilSayfasi(ttk.Frame):
    AD = "profil"

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, padding=15)
        self.app = app

        bilgiler = ttk.LabelFrame(self, text="Hesap Bilgileri", padding=12)
        bilgiler.pack(fill="x")
        self.tc_etiket = self._bilgi(bilgiler, 0, 0, "TC Kimlik No:")
        self.ad_etiket = self._bilgi(bilgiler, 0, 2, "Ad:")
        self.soyad_etiket = self._bilgi(bilgiler, 1, 0, "Soyad:")
        self.bakiye_etiket = self._bilgi(bilgiler, 1, 2, "Bakiye:")

        formlar = ttk.Frame(self)
        formlar.pack(fill="both", expand=True, pady=10)

        sifre_cerceve = ttk.LabelFrame(formlar, text="Şifre Değiştir", padding=12)
        sifre_cerceve.pack(fill="x", pady=(0, 10))
        self.sifre_mevcut = self._alan(sifre_cerceve, 0, "Mevcut Şifre", goster="*")
        self.sifre_yeni = self._alan(sifre_cerceve, 1, "Yeni Şifre (6 hane)", goster="*")
        self.sifre_yeni_tekrar = self._alan(sifre_cerceve, 2, "Yeni Şifre (Tekrar)", goster="*")
        ttk.Button(sifre_cerceve, text="Şifreyi Değiştir", command=self._sifre_degistir).grid(
            row=3, column=1, sticky="e", pady=(8, 0)
        )

        isim_cerceve = ttk.LabelFrame(formlar, text="İsim Değiştir", padding=12)
        isim_cerceve.pack(fill="x", pady=(0, 10))
        self.isim_mevcut = self._alan(isim_cerceve, 0, "Mevcut Ad")
        self.isim_yeni = self._alan(isim_cerceve, 1, "Yeni Ad")
        ttk.Button(isim_cerceve, text="İsmi Değiştir", command=self._isim_degistir).grid(
            row=2, column=1, sticky="e", pady=(8, 0)
        )

        kapatma_cerceve = ttk.LabelFrame(formlar, text="Hesabı Kapat", padding=12)
        kapatma_cerceve.pack(fill="x")
        self.kapatma_sifre = self._alan(kapatma_cerceve, 0, "Şifre", goster="*")
        self.kapatma_kurtarma = self._alan(kapatma_cerceve, 1, "Kurtarma Kodu", goster="*")
        ttk.Button(kapatma_cerceve, text="Hesabı Kapat", command=self._hesabi_kapat).grid(
            row=2, column=1, sticky="e", pady=(8, 0)
        )

        alt = ttk.Frame(self)
        alt.pack(fill="x")
        ttk.Button(alt, text="Geri", command=lambda: self.app.sayfa_goster("islem")).pack(side="left")

    def _bilgi(self, cerceve, satir, kolon, etiket):
        ttk.Label(cerceve, text=etiket).grid(row=satir, column=kolon, sticky="w", padx=(0, 12), pady=3)
        deger = ttk.Label(cerceve, text="", font=("Helvetica", 11, "bold"))
        deger.grid(row=satir, column=kolon + 1, sticky="w", pady=3)
        return deger

    def _alan(self, cerceve, satir, etiket, goster=None):
        ttk.Label(cerceve, text=etiket).grid(row=satir, column=0, sticky="w", pady=4, padx=(0, 12))
        alan = ttk.Entry(cerceve, show=goster, width=24)
        alan.grid(row=satir, column=1, sticky="w", pady=4)
        return alan

    def yenile(self):
        bilgi = db.profil_bilgi(self.app.kullanici["tc"])
        self.tc_etiket.config(text=bilgi[0])
        self.ad_etiket.config(text=bilgi[1])
        self.soyad_etiket.config(text=bilgi[2])
        self.bakiye_etiket.config(text=tl_format(bilgi[3]))
        for alan in (
            self.sifre_mevcut, self.sifre_yeni, self.sifre_yeni_tekrar,
            self.isim_mevcut, self.isim_yeni, self.kapatma_sifre, self.kapatma_kurtarma,
        ):
            alan.delete(0, tk.END)

    def _sonuc_goster(self, sonuc):
        basarili, mesaj = sonuc
        if basarili:
            messagebox.showinfo("Başarılı", mesaj)
        else:
            messagebox.showerror("Hata", mesaj)
        self.yenile()
        return basarili

    def _sifre_degistir(self):
        if (
            not self.sifre_mevcut.get().strip()
            or not self.sifre_yeni.get().strip()
            or not self.sifre_yeni_tekrar.get().strip()
        ):
            messagebox.showwarning("Uyarı", "Tüm şifre alanları doldurulmalıdır.")
            return
        self._sonuc_goster(
            db.sifre_degistir(
                self.app.kullanici["id"],
                self.sifre_mevcut.get(),
                self.sifre_yeni.get(),
                self.sifre_yeni_tekrar.get(),
            ),
        )

    def _isim_degistir(self):
        if not self.isim_mevcut.get().strip() or not self.isim_yeni.get().strip():
            messagebox.showwarning("Uyarı", "Mevcut ad ve yeni ad boş olamaz.")
            return
        self._sonuc_goster(
            db.isim_degistir(
                self.app.kullanici["id"], self.isim_mevcut.get(), self.isim_yeni.get()
            ),
        )

    def _hesabi_kapat(self):
        if not self.kapatma_sifre.get().strip() or not self.kapatma_kurtarma.get().strip():
            messagebox.showwarning("Uyarı", "Şifre ve kurtarma kodu boş olamaz.")
            return
        if not messagebox.askyesno(
            "Onay", "Hesabınızı kapatmak istediğinize emin misiniz? Bu işlem geri alınamaz."
        ):
            return
        basarili, mesaj = db.hesabi_kapat(
            self.app.kullanici["id"], self.kapatma_sifre.get(), self.kapatma_kurtarma.get()
        )
        if basarili:
            messagebox.showinfo("Başarılı", mesaj)
            self.app.cikis_yapildi()
        else:
            messagebox.showerror("Hata", mesaj)
            self.yenile()


if __name__ == "__main__":
    BankaApp().mainloop()
