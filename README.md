# Sertifika Üretici ve Toplu E-Posta Gönderici

Etkinlik ve zirve katılımcıları için şablon görsel üzerinden kişiselleştirilmiş PDF sertifikalar üreten ve Gmail SMTP üzerinden toplu olarak gönderen Python otomasyonu.

## Özellikler

- **Oransal Koordinat Sistemi ve Cetvel Modu:** Şablon çözünürlüğünden bağımsız yüzdelik hizalama (`y_orani`, `font_orani`) ve doğru yüksekliği bulmak için görsele `%10`'luk kırmızı kılavuz çizgileri çizen `TEST_MODU` önizlemesi yapar.
- **Merkezi Yapılandırma (`ayarlar.json`):** Python kodlarına dokunmadan şablon dosyası, yazı tipi, ön ek (`SN. `), yazı rengi ve e-posta içeriğini tek dosya üzerinden yönetebilme.
- **Kaldığı Yerden Devam Etme:** Her başarılı gönderimden sonra `katilimcilar.csv` dosyasındaki `Durum` sütununu güncelleyerek internet kesintisi veya limit durumlarında çift gönderimi önler.
- **Dosya Kilidi ve Limit Koruması:** CSV dosyası Excel'de açık unutulduğunda gönderimi başlatmadan durdurur, Gmail günlük gönderim sınırına ulaşıldığında güvenli çıkış ve spam filtresine karşı gönderimler arası rastgele bekleme süresi ayarlar.

## Klasör Yapısı

```text
oto-sertifika/
├── sertifika_uret.py        # Katılımcı listesine göre PDF sertifikaları üretir
├── mail_gonder.py           # Üretilen PDF'leri katılımcılara e-posta ile gönderir
├── ayarlar.json             # Tasarım koordinatları, font ve mail metni ayarları
├── requirements.txt         # Gerekli Python kütüphaneleri
├── ornek_katilimcilar.csv   # Örnek katılımcı listesi formatı
├── ornek_sablon.png         # Temsili sertifika şablonu
├── .env.example             # Ortam değişkenleri şablonu
└── .gitignore               # Gizli anahtar ve kişisel veri koruması
```

## Kurulum ve Kullanım

### 1. Gerekli Kütüphanelerin Kurulumu
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Gmail Hesap Ayarları
`.env.example` dosyasının adını `.env` olarak değiştirin ve Google hesabınızdan aldığınız 16 haneli **Uygulama Şifresi** bilgisini girin:
```env
GMAIL_ADRESI=hesabiniz@gmail.com
GMAIL_UYGULAMA_SIFRESI=xxxx xxxx xxxx xxxx
```

### 3. Katılımcı Listesi ve Tasarım Ayarları
1. `ornek_katilimcilar.csv` dosyasını `katilimcilar.csv` olarak değiştirip katılımcı bilgilerini `Ad Soyad;E-posta` düzeninde **CSV UTF-8** formatında kaydedin.
2. Kendi sertifika şablonunuzu klasöre ekleyip `ayarlar.json` içindeki `sablon_yolu`, `y_orani`, `yazi_rengi` ve mail metni alanlarını düzenleyin. *(Windows harici bir işletim sistemi kullanıyorsanız `font_yolu` alanına sisteminizdeki bir `.ttf` dosyasının yolunu girin.)*

### 4. Çalıştırma
Önce tüm sertifikaları PDF olarak üretin:
```bash
python sertifika_uret.py
```
Ardından `katilimcilar.csv` dosyasının kapalı olduğundan emin olup gönderimi başlatın:
```bash
python mail_gonder.py
```
