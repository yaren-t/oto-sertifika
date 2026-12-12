"""
Bu kod, ciktilar/ klasöründe üretilen PDF sertifikalarını katilimcilar.csv
dosyasındaki e-posta adreslerine Gmail üzerinden gönderir.

Özellikler:
- Gönderim durumunu CSV'ye işleyerek kaldığı yerden devam edebilme
- Günlük Gmail gönderim limitine (100 mail) takıldığında güvenli duruş
- Hatalı adresleri atlayıp işlem sonunda düzeltme ve yeniden gönderme (Kurtarma Turu)
"""

import os
import json
import time
import random
import smtplib
from email.message import EmailMessage
import pandas as pd
from dotenv import load_dotenv

# .env dosyasındaki gizli hesap bilgilerini ortam değişkenlerine yükle
load_dotenv()

# 1. PROJE VE E-POSTA AYARLARI
GONDEREN_MAIL = os.getenv("GMAIL_ADRESI")
UYGULAMA_SIFRESI = os.getenv("GMAIL_UYGULAMA_SIFRESI")

CSV_YOLU = "katilimcilar.csv"
CIKTI_KLASORU = "ciktilar"

with open("ayarlar.json", "r", encoding="utf-8") as f:
    AYARLAR = json.load(f)

GONDEREN_ADI = AYARLAR["gonderen_adi"]
MAIL_KONUSU = AYARLAR["mail_konusu"]
MAIL_ICERIGI = AYARLAR["mail_icerigi"]


# 2. YARDIMCI FONKSİYONLAR
def mail_paketle_ve_yolla(smtp, ad_soyad: str, alici_mail: str) -> tuple[bool, str]:
    """
    Tek bir katılımcı için PDF ekli e-posta paketini hazırlar ve gönderir.
    Dönüş: (Başarılı mı? [True/False], Hata varsa açıklaması)
    """
    guvenli_isim = ad_soyad.replace(" ", "_")
    pdf_yolu = os.path.join(CIKTI_KLASORU, f"{guvenli_isim}.pdf")

    # Sertifika PDF'i henüz üretilmemişse mail atmaya çalışma
    if not os.path.exists(pdf_yolu):
        return False, f"PDF bulunamadı ({pdf_yolu})"

    # E-posta üst bilgilerini ve metin içeriğini oluştur
    msg = EmailMessage()
    msg["Subject"] = MAIL_KONUSU
    msg["From"] = f"{GONDEREN_ADI} <{GONDEREN_MAIL}>"
    msg["To"] = alici_mail
    msg.set_content(MAIL_ICERIGI.format(ad_soyad=ad_soyad))

    # PDF dosyasını ikili (binary) modda okuyup e-postaya ekle
    with open(pdf_yolu, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="pdf",
            filename=f"{guvenli_isim}_Sertifika.pdf",
        )

    # Hazırlanan paketi SMTP sunucusu üzerinden gönder
    try:
        smtp.send_message(msg)
        return True, ""
    except Exception as hata:
        return False, str(hata)


# 3. ANA GÖNDERİM VE KURTARMA SÜRECİ
def main():
    # .env dosyası eksik doldurulmuşsa işlemi başlatma
    if not GONDEREN_MAIL or not UYGULAMA_SIFRESI:
        print("HATA: .env dosyasında GMAIL_ADRESI veya GMAIL_UYGULAMA_SIFRESI eksik!")
        return

    df = pd.read_csv(CSV_YOLU, sep=None, engine="python", encoding="utf-8-sig")

    # Excel açıksa tek bir mail bile atmadan işlemi durdur
    try:
        with open(CSV_YOLU, "a", encoding="utf-8-sig"):
            pass
    except PermissionError:
        print("DURDU: 'katilimcilar.csv' Excel'de açık! Önce Excel'i kapatın. Hiçbir mail gönderilmedi.")
        return

    # Takip için 'Durum' sütunu yoksa oluştur ve boş değerleri metne çevir

    if "Durum" not in df.columns:
        df["Durum"] = ""
    df["Durum"] = df["Durum"].fillna("").astype(str)

    # Gmail SSL sunucusuna (Port 465) güvenli bağlantı aç
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(GONDEREN_MAIL, UYGULAMA_SIFRESI)
        print("Gmail bağlantısı başarılı. Gönderim başlıyor...\n")

        # 1. TUR: TOPLU GÖNDERİM DÖNGÜSÜ
        for index, satir in df.iterrows():
            # Daha önce gönderilmiş kişileri atla (kaldığı yerden devam etme mantığı)
            if satir["Durum"].strip() == "Gönderildi":
                continue

            ad_soyad = str(satir["Ad Soyad"]).strip()
            alici_mail = str(satir["E-posta"]).strip()

            basarili, hata_mesaji = mail_paketle_ve_yolla(smtp, ad_soyad, alici_mail)

            if basarili:
                df.at[index, "Durum"] = "Gönderildi"
                # Olası kesintilerde veri kaybı olmaması için her mailde CSV'yi güncelle
                df.to_csv(CSV_YOLU, sep=";", index=False, encoding="utf-8-sig")
                print(f"[{index + 1}/{len(df)}] Gönderildi -> {ad_soyad} ({alici_mail})")
                time.sleep(random.uniform(10, 20))
            else:
                # Günlük 100 mail limiti dolduysa kalan kişileri hatalı işaretlemeden dur
                if "5.4.5" in hata_mesaji or "Daily user sending limit" in hata_mesaji:
                    print("\n[DURDU] Günlük Gmail gönderim limitine (100 mail) ulaşıldı. Yarın devam edebilirsiniz.")
                    return

                # Tekil adres/gönderim hatası varsa işaretle ve sıradaki kişiye geç
                df.at[index, "Durum"] = "Gönderilemedi"
                df.to_csv(CSV_YOLU, sep=";", index=False, encoding="utf-8-sig")
                print(f"[{index + 1}/{len(df)}] HATA (Atlandı) -> {ad_soyad} ({alici_mail}) | Sebep: {hata_mesaji}")

        # 2. TUR: GÖNDERİLEMEYEN KAYITLAR İÇİN KURTARMA TURU
        hatali_indeksler = df.index[df["Durum"] == "Gönderilemedi"].tolist()

        if hatali_indeksler:
            print(f"\n--- Gönderilemeyen {len(hatali_indeksler)} kişi bulundu. Yeni mail adresleri isteniyor ---")

            for index in hatali_indeksler:
                ad_soyad = str(df.at[index, "Ad Soyad"]).strip()
                eski_mail = str(df.at[index, "E-posta"]).strip()

                yeni_mail = input(
                    f"\n'{ad_soyad}' (Hatalı: {eski_mail}) için yeni e-posta girin (Atlamak için Enter): "
                ).strip()

                # Kullanıcı Enter'a basıp boş geçerse bu kişiyi atla
                if not yeni_mail:
                    print(f"-> {ad_soyad} atlandı, 'Gönderilemedi' olarak bırakıldı.")
                    continue

                # Yeni adresi tabloya yaz ve ikinci kez göndermeyi dene
                df.at[index, "E-posta"] = yeni_mail
                basarili, hata_mesaji = mail_paketle_ve_yolla(smtp, ad_soyad, yeni_mail)

                if basarili:
                    df.at[index, "Durum"] = "Gönderildi"
                    print(f"-> BAŞARILI: {ad_soyad} ({yeni_mail}) adresine gönderildi.")
                    time.sleep(random.uniform(10, 20))
                else:
                    print(f"-> İKİNCİ DENEME BAŞARISIZ: {ad_soyad} ({yeni_mail}) | Sebep: {hata_mesaji}")

                df.to_csv(CSV_YOLU, sep=";", index=False, encoding="utf-8-sig")

    print("\nTüm işlemler tamamlandı. Program sonlandırıldı.")


if __name__ == "__main__":
    main()