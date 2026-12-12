import os
import json
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

TEST_MODU = False  # True: Cetvelli tek önizleme üretir | False: Tüm sertifikaları üretir

CSV_YOLU = "katilimcilar.csv"
CIKTI_KLASORU = "ciktilar"

with open("ayarlar.json", "r", encoding="utf-8") as f:
    AYARLAR = json.load(f)

SABLON_YOLU = AYARLAR["sablon_yolu"]
FONT_YOLU = AYARLAR["font_yolu"]
ON_EK = AYARLAR["on_ek"]
FONT_ORANI = AYARLAR["font_orani"]
Y_ORANI = AYARLAR["y_orani"]
YAZI_RENGI = tuple(AYARLAR["yazi_rengi"])


def cetvel_ciz(img: Image.Image) -> Image.Image:
    """Doğru yüksekliği görmen için görsele %10'luk dilimlerle kırmızı çizgiler çizer."""
    kopya = img.copy()
    draw = ImageDraw.Draw(kopya)
    for yuzde in range(10, 100, 10):
        y = int(kopya.height * (yuzde / 100))
        draw.line([(0, y), (kopya.width, y)], fill=(220, 53, 69), width=2)
        draw.text((20, y + 5), f"%{yuzde} (Y={y})", fill=(220, 53, 69))
    return kopya


def main():
    os.makedirs(CIKTI_KLASORU, exist_ok=True)
    df = pd.read_csv(CSV_YOLU, sep=None, engine="python", encoding="utf-8-sig")

    # Şablonun boyutunu ölçüp yazı boyutunu ve konumunu orantılı hesapla
    ornek_img = Image.open(SABLON_YOLU)
    font_boyutu = int(ornek_img.height * FONT_ORANI)
    font = ImageFont.truetype(FONT_YOLU, font_boyutu)
    x_merkez = ornek_img.width / 2
    y_konum = int(ornek_img.height * Y_ORANI)

    if TEST_MODU:
        ilk_isim = f"{ON_EK}{str(df.iloc[0]['Ad Soyad']).strip()}"
        img = ornek_img.convert("RGB")
        draw = ImageDraw.Draw(img)

        # anchor="mb" -> Yatayda tam ortaya (m), dikeyde yazının alt tabanına (b) hizalar
        draw.text((x_merkez, y_konum), ilk_isim, fill=YAZI_RENGI, font=font, anchor="mb")


        test_yolu = os.path.join(CIKTI_KLASORU, "test_onizleme.png")
        cetvel_ciz(img).save(test_yolu)
        print(f"Önizleme hazır: {test_yolu}")
        return

    for index, satir in df.iterrows():
        ham_isim = satir.get("Ad Soyad")
        if pd.isna(ham_isim) or not str(ham_isim).strip():
            continue

        ad_soyad = str(ham_isim).strip()
        yazilacak_isim = f"{ON_EK}{ad_soyad}"
        img = Image.open(SABLON_YOLU).convert("RGB")
        draw = ImageDraw.Draw(img)

        draw.text((x_merkez, y_konum), yazilacak_isim, fill=YAZI_RENGI, font=font, anchor="mb")


        guvenli_isim = ad_soyad.replace(" ", "_")
        cikti_yolu = os.path.join(CIKTI_KLASORU, f"{guvenli_isim}.pdf")
        img.save(cikti_yolu, "PDF", resolution=100.0, quality=85)
        print(f"[{index + 1}/{len(df)}] Oluşturuldu: {cikti_yolu}")


if __name__ == "__main__":
    main()