"""Akıllı Ofis Enerji Tahmini proje raporunu PDF olarak üretir."""

from __future__ import annotations

from pathlib import Path
import platform
import sys

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "outputs" / "figures"
TABLES = ROOT / "outputs" / "tables"
REPORT_DIR = ROOT / "report"
OUTPUT_PDF = REPORT_DIR / "Akilli_Ofis_Enerji_Tahmini_Proje_Raporu.pdf"


def register_fonts() -> tuple[str, str]:
    candidates = [
        (
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf"),
        ),
        (
            Path("C:/Windows/Fonts/calibri.ttf"),
            Path("C:/Windows/Fonts/calibrib.ttf"),
        ),
    ]
    for regular_path, bold_path in candidates:
        if regular_path.exists() and bold_path.exists():
            pdfmetrics.registerFont(TTFont("ReportRegular", str(regular_path)))
            pdfmetrics.registerFont(TTFont("ReportBold", str(bold_path)))
            return "ReportRegular", "ReportBold"
    return "Helvetica", "Helvetica-Bold"


REGULAR_FONT, BOLD_FONT = register_fonts()
PAGE_WIDTH, PAGE_HEIGHT = A4


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="ReportTitle",
        fontName=BOLD_FONT,
        fontSize=25,
        leading=31,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=20,
    )
)
styles.add(
    ParagraphStyle(
        name="ReportSubtitle",
        fontName=REGULAR_FONT,
        fontSize=13,
        leading=19,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#44546A"),
    )
)
styles.add(
    ParagraphStyle(
        name="SectionTitle",
        fontName=BOLD_FONT,
        fontSize=16,
        leading=21,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=10,
        spaceAfter=9,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="SubsectionTitle",
        fontName=BOLD_FONT,
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2F5597"),
        spaceBefore=8,
        spaceAfter=5,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyTR",
        fontName=REGULAR_FONT,
        fontSize=9.5,
        leading=14,
        alignment=TA_JUSTIFY,
        textColor=colors.HexColor("#222222"),
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="BulletTR",
        fontName=REGULAR_FONT,
        fontSize=9.2,
        leading=13.2,
        leftIndent=13,
        firstLineIndent=-8,
        spaceAfter=3,
    )
)
styles.add(
    ParagraphStyle(
        name="CaptionTR",
        fontName=REGULAR_FONT,
        fontSize=8.2,
        leading=11,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#555555"),
        spaceAfter=9,
    )
)
styles.add(
    ParagraphStyle(
        name="SmallTR",
        fontName=REGULAR_FONT,
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#333333"),
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeaderTR",
        fontName=BOLD_FONT,
        fontSize=7.5,
        leading=10,
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="CalloutTR",
        fontName=BOLD_FONT,
        fontSize=10.5,
        leading=15,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#17365D"),
        backColor=colors.HexColor("#EAF2F8"),
        borderColor=colors.HexColor("#9FBAD0"),
        borderWidth=0.6,
        borderPadding=8,
        spaceBefore=5,
        spaceAfter=10,
    )
)


def P(text: str, style: str = "BodyTR") -> Paragraph:
    return Paragraph(text, styles[style])


def bullet(text: str) -> Paragraph:
    return P(f"• {text}", "BulletTR")


def section(title: str) -> list:
    return [P(title, "SectionTitle")]


def subsection(title: str) -> list:
    return [P(title, "SubsectionTitle")]


def dataframe_table(
    frame: pd.DataFrame,
    widths: list[float] | None = None,
    font_size: float = 7.2,
) -> Table:
    display_frame = frame.copy()
    data = [
        [P(str(column), "TableHeaderTR") for column in display_frame.columns]
    ]
    for row in display_frame.itertuples(index=False, name=None):
        data.append([P(str(value), "SmallTR") for value in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), BOLD_FONT),
                ("FONTSIZE", (0, 0), (-1, -1), font_size),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C9D6")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7F9")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def report_image(filename: str, caption: str, max_height: float = 11.4 * cm) -> list:
    path = FIGURES / filename
    if not path.exists():
        return [P(f"Görsel bulunamadı: {filename}", "CaptionTR")]
    image = Image(str(path))
    max_width = 17.0 * cm
    scale = min(max_width / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    image.hAlign = "CENTER"
    return [image, P(caption, "CaptionTR")]


def header_footer(canvas, document):
    canvas.saveState()
    canvas.setFont(REGULAR_FONT, 7.5)
    canvas.setFillColor(colors.HexColor("#6B7785"))
    canvas.drawString(2 * cm, PAGE_HEIGHT - 1.05 * cm, "Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi")
    canvas.drawRightString(PAGE_WIDTH - 2 * cm, 0.8 * cm, f"Sayfa {document.page}")
    canvas.setStrokeColor(colors.HexColor("#D9E2E9"))
    canvas.line(2 * cm, PAGE_HEIGHT - 1.2 * cm, PAGE_WIDTH - 2 * cm, PAGE_HEIGHT - 1.2 * cm)
    canvas.restoreState()


def load_tables():
    return {
        "split": pd.read_csv(TABLES / "time_split_summary.csv"),
        "validation": pd.read_csv(TABLES / "validation_model_comparison.csv"),
        "final": pd.read_csv(TABLES / "final_test_results.csv"),
        "cases": pd.read_csv(TABLES / "required_case_studies.csv"),
        "features": pd.read_csv(TABLES / "feature_dictionary.csv"),
        "importance": pd.read_csv(TABLES / "tree_permutation_importance.csv"),
        "ridge": pd.read_csv(TABLES / "ridge_validation_experiments.csv"),
        "tree": pd.read_csv(TABLES / "tree_validation_experiments.csv"),
    }


def build_story() -> list:
    t = load_tables()
    story: list = []

    story += [Spacer(1, 2.2 * cm)]
    story += [P("Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi", "ReportTitle")]
    story += [P("Veri İnceleme, Günlük Tahmin ve Model Karşılaştırması", "ReportSubtitle")]
    story += [Spacer(1, 1.6 * cm)]
    story += [P("PROJE RAPORU", "ReportTitle")]
    story += [Spacer(1, 1.6 * cm)]
    story += [P("Veri seti: UCI Appliances Energy Prediction", "ReportSubtitle")]
    story += [P("Hedef: Ertesi günün cihaz enerji tüketimi (kWh/gün)", "ReportSubtitle")]
    story += [P("Rapor tarihi: 11 Aralık 2026", "ReportSubtitle")]
    story += [Spacer(1, 2.2 * cm)]
    story += [P("Bu rapor karar desteği sağlar; otomatik ekipman kontrolü veya otomatik mali karar üretmez.", "CalloutTR")]
    story += [PageBreak()]

    story += section("İçindekiler")
    for item in [
        "1. Yönetici özeti",
        "2. İş problemi, kullanıcı ve karar bağlamı",
        "3. Veri kaynağı, lisans, zaman aralığı ve veri sözleşmesi",
        "4. Veri kalite raporu",
        "5. Günlük toplulaştırma ve birim dönüşümü",
        "6. Keşifsel analiz ve iş bulguları",
        "7. Özellik mühendisliği",
        "8. Zaman bazlı doğrulama tasarımı",
        "9. Baseline ve model karşılaştırması",
        "10. Final test sonuçları",
        "11. Hata analizi ve vaka incelemeleri",
        "12. Özellik etkisi ve model yorumu",
        "13. Operasyonel öneri ve sınırlılıklar",
        "14. Sonuç ve sonraki adımlar",
        "Ekler: veri sözlüğü, deney özeti, çalıştırma talimatı ve agent geçiş planı",
    ]:
        story += [bullet(item)]
    story += [P("Bu rapordaki sayılar, tablolar ve grafikler proje notebook'larında elde ettiğim sonuçlara dayanmaktadır.", "CalloutTR")]

    story += section("1. Yönetici özeti")
    story += [P(
        "Bu projede ertesi günün cihaz enerji tüketimini tahmin etmeye çalıştım. Önce 19.735 adet 10 dakikalık ölçümü kontrol ettim. İlk ve son gün tam olmadığı için bu iki günü kullanmadım. Böylece 136 tam günlük kayıt elde ettim. Gecikmeli özellikleri oluşturduktan sonra modelleme için 129 gün kaldı."
    )]
    story += [P(
        "Veriyi tarih sırasını bozmadan 90 eğitim, 19 doğrulama ve 20 test günü olarak ayırdım. Naive lag-1, Naive lag-7, Ridge ve HistGradientBoosting modellerini karşılaştırdım. Doğrulama döneminde en düşük MAE 2,580 kWh ile Naive lag-7 modelinde çıktı. Bu nedenle final model olarak bu basit yöntemi seçtim."
    )]
    story += [P(
        "Final test sonucunda MAE 3,764 kWh, RMSE 5,660 kWh ve WAPE %27,51 oldu. Model haftalık düzenin korunduğu günlerde iyi sonuç verdi. Ancak ani yükselişleri yakalayamadı. Yüksek tüketimli test günlerinde MAE 9,933 kWh'a çıktı. Bu yüzden tahmini günlük planlamada bir başlangıç değeri olarak görüyorum; yüksek tüketim kararlarında ek kontrol yapılması gerekiyor."
    )]
    story += [P("Kısa sonuç: Lag-7 yöntemi kolay uygulanabilir bir referans veriyor, fakat yüksek tüketim uyarısı için tek başına yeterli değil.", "CalloutTR")]

    story += section("2. İş problemi, kullanıcı ve karar bağlamı")
    story += [P(
        "Bu çalışmanın kullanıcısı tesis yöneticisi ve enerji operasyon ekibidir. Amaç, ertesi gün için yaklaşık bir tüketim değeri sunarak planlamayı kolaylaştırmaktır. Tahmin klima, aydınlatma ve yoğun kullanım hazırlığında yardımcı olabilir. Yine de sistem işletme kararını kendi başına vermemeli ve ekipmanları otomatik olarak kontrol etmemelidir."
    )]
    for text in [
        "Tahmin ufku: bir sonraki gün.",
        "Hedef: günlük Appliances toplamı, kWh/gün.",
        "Karar: planlama için beklenen tüketim referansı ve ek inceleme ihtiyacı.",
        "Karar sınırı: insan onayı olmadan kritik operasyon veya mali işlem yapılmaz.",
    ]:
        story += [bullet(text)]

    story += section("3. Veri kaynağı, lisans, zaman aralığı ve veri sözleşmesi")
    source_rows = pd.DataFrame(
        [
            ["Veri seti", "Appliances Energy Prediction"],
            ["Yayıncı", "UCI Machine Learning Repository"],
            ["Atıf", "Candanedo, L. (2017). Appliances Energy Prediction [Dataset]."],
            ["DOI", "10.24432/C5VC8G"],
            ["Lisans", "Creative Commons Attribution 4.0 International (CC BY 4.0)"],
            ["Kaynak adresi", "https://archive.ics.uci.edu/dataset/374/appliances-energy-prediction"],
            ["Kullanılan dosya", "energydata_complete.csv"],
            ["Yerel indirme tarihi", "11 Aralık 2026"],
            ["Ham dönem", "11 Ocak 2016 17:00 - 27 Mayıs 2016 18:00"],
            ["Ölçüm sıklığı", "10 dakika"],
        ],
        columns=["Alan", "Değer"],
    )
    story += [dataframe_table(source_rows, [4.2 * cm, 12.5 * cm])]
    story += [Spacer(1, 0.2 * cm)]
    story += [P(
        "Veri sözleşmesi: date zaman damgası; Appliances ve lights Wh; sıcaklıklar °C; bağıl nemler %; Press_mm_hg mmHg; Windspeed m/s; Visibility km; Tdewpoint °C birimindedir. rv1 ve rv2 rastgele değişkenlerdir ve tahmin özelliklerine alınmamıştır. Veri setinde bulunmayan doluluk, çalışan sayısı veya cihaz programı gerçek ölçüm gibi eklenmemiştir."
    )]

    story += section("4. Veri kalite raporu")
    quality = pd.DataFrame(
        [
            ["Ham boyut", "19.735 satır, 29 kolon"],
            ["Geçersiz tarih", "0"],
            ["Eksik değer", "0"],
            ["Tam yinelenen satır", "0"],
            ["Yinelenen zaman damgası", "0"],
            ["Ardışık ölçüm aralığı", "Tümünde 10 dakika"],
            ["Takvim günü", "138"],
            ["Tam kapsamalı gün", "136"],
            ["Eksik kapsamalı gün", "2"],
            ["Dışlanan günler", "11 Ocak (%29,17), 27 Mayıs (%75,69)"],
        ],
        columns=["Kontrol", "Sonuç"],
    )
    story += [dataframe_table(quality, [6 * cm, 10.7 * cm])]
    story += [P(
        "İlk ve son günü sıfırla tamamlamadım. Böyle bir işlem günlük toplamı yapay biçimde düşürecekti. Bu yüzden iki kısmi günü dışarıda bıraktım. Kalan günlerin her birinde beklenen 144 ölçüm vardı. Günlük hedefte sıfır veya negatif değer çıkmadı. IQR yöntemiyle yüksek görünen günleri de gerçek tüketim davranışı olabileceği için silmedim."
    )]
    story += report_image("01_daily_measurement_coverage.png", "Şekil 1. Günlük ölçüm kapsamı. İlk ve son gün kısmi, aradaki 136 gün %100 kapsamalıdır. Operasyonel anlam: eksik günler yayımlanmadan önce işaretlenmeli veya dışlanmalıdır.")

    story += section("5. Günlük toplulaştırma ve birim dönüşümü")
    story += [P(
        "Her tam gün için 144 adet 10 dakikalık Appliances ölçümünü topladım. Kaynak sütun Wh biriminde olduğu için sonucu 1000'e bölerek günlük kWh değerini elde ettim:"
    )]
    story += [P("daily_energy_kwh = Σ Appliances / 1000", "CalloutTR")]
    daily_summary = pd.DataFrame(
        [
            ["Geçerli günlük kayıt", "136"],
            ["Dönem", "12 Ocak 2016 - 26 Mayıs 2016"],
            ["Ortalama", "14,025 kWh"],
            ["Standart sapma", "4,368 kWh"],
            ["Minimum", "5,400 kWh"],
            ["Medyan", "13,255 kWh"],
            ["Maksimum", "27,150 kWh"],
        ],
        columns=["Özet", "Değer"],
    )
    story += [dataframe_table(daily_summary, [7 * cm, 9.7 * cm])]
    story += report_image("02_daily_energy_distribution.png", "Şekil 2. Günlük enerji tüketimi dağılımı. Dağılım sağ kuyrukludur ve az sayıda yüksek tüketimli gün vardır. Operasyonel anlam: ortalama tek başına pik günleri temsil etmez.")

    story += section("6. Keşifsel analiz ve iş bulguları")
    story += report_image("03_daily_energy_time_series.png", "Şekil 3. Günlük enerji tüketiminin zaman içindeki değişimi. Dönem boyunca sabit bir seviye yoktur ve kısa süreli sıçramalar görülür. Operasyonel anlam: sabit bütçe yerine günlük izleme gerekir.")
    story += report_image("04_weekday_weekend_comparison.png", "Şekil 4. Hafta içi/hafta sonu ve haftanın günlerine göre tüketim. Günler arasında dağılım farkı vardır ancak gruplar güçlü biçimde ayrışmaz. Operasyonel anlam: takvim bilgisi yararlı olabilir fakat tek başına yeterli değildir.")
    story += report_image("05_weather_lighting_relationships.png", "Şekil 5. Hava, iç-dış sıcaklık farkı, nem ve aydınlatma ilişkileri. Aynı gün aydınlatma ile cihaz tüketimi arasında pozitif ilişki görülür; aynı gün gerçekleşen değerler ana ertesi-gün modeline sızıntı riski nedeniyle alınmamıştır.")
    story += report_image("06_daily_correlation_heatmap.png", "Şekil 6. Günlük Pearson korelasyonları. Enerji ile aydınlatma korelasyonu 0,29; dış sıcaklık korelasyonu yaklaşık -0,01'dir. Korelasyon nedensellik değildir.")
    story += report_image("07_historical_consumption_signals.png", "Şekil 7. Geçmiş tüketim sinyalleri. lag-1 ve lag-7 doğrusal ilişkileri zayıftır; haftalık örüntü yine de doğrulama döneminde en iyi operasyonel baseline'ı vermiştir.")
    story += [P(
        "Grafiklerde yüksek tüketimin bazı tekil günlerde ortaya çıktığını gördüm. Geçmiş tüketim ile bugünkü tüketim arasındaki doğrusal ilişki güçlü değildi. Buna rağmen lag-7 doğrulama döneminde en iyi sonucu verdi. Aynı günün hava ve aydınlatma değerlerini ana modele koymadım; çünkü ertesi gün tahmini yapılırken bu gerçekleşmiş değerler henüz bilinmiyor."
    )]

    story += section("7. Özellik mühendisliği")
    story += [P(
        "Özellikleri üç grupta hazırladım: takvim, geçmiş tüketim ve önceki güne ait hava/operasyon bilgileri. Rolling değişkenlerden önce shift(1) uyguladım. Böylece tahmin etmeye çalıştığım günün tüketimi kendi özelliklerinin içine girmedi. Gelecek bilgisi taşıyan shift(-1) kullanmadım."
    )]
    feature_preview = t["features"].copy()
    feature_preview.columns = ["Özellik", "Kaynak", "Hesaplama", "Birim", "Tahminde mevcut"]
    story += [dataframe_table(feature_preview, [3.5 * cm, 2.8 * cm, 5.5 * cm, 2.1 * cm, 2.5 * cm], 6.4)]

    story += section("8. Zaman bazlı doğrulama tasarımı")
    story += [P(
        "Zaman serisinde gelecek bilgisi geçmişe karışmasın diye rastgele bölme kullanmadım. İlk %69,77'lik kısmı eğitim, sonraki %14,73'lük kısmı doğrulama ve son %15,50'lik kısmı test olarak ayırdım. Model ve hiperparametre seçimini test verisine bakmadan yaptım. Test bölümünü seçim bittikten sonra bir kez kullandım."
    )]
    split = t["split"].copy()
    split.columns = ["Dönem", "Kayıt", "Başlangıç", "Bitiş", "Oran (%)"]
    story += [dataframe_table(split, [3.2 * cm, 2.2 * cm, 4 * cm, 4 * cm, 2.5 * cm])]
    story += report_image("08_time_based_data_split.png", "Şekil 8. Kronolojik eğitim, doğrulama ve final test ayrımı. Operasyonel anlam: gelecek dönem bilgisi model seçim sürecine sızdırılmamıştır.")
    story += [P(
        "Ridge ve HistGradientBoosting ön işlemleri scikit-learn Pipeline/ColumnTransformer içinde uygulanmış; imputation, scaling ve encoding yalnızca eğitim verisine fit edilmiştir."
    )]

    story += section("9. Baseline ve model karşılaştırması")
    validation = t["validation"][["model", "MAE_kWh", "RMSE_kWh", "WAPE_percent", "mean_error_kWh", "baseline_improvement_percent"]].copy()
    validation.columns = ["Model", "MAE", "RMSE", "WAPE (%)", "Ort. hata", "Baseline iyileşmesi (%)"]
    validation = validation.round(3)
    story += [dataframe_table(validation, [4.1 * cm, 2 * cm, 2 * cm, 2.4 * cm, 2.5 * cm, 3.7 * cm])]
    story += [P(
        "Doğrulama döneminde Naive lag-7 modeli 2,580 kWh MAE elde etti. Ridge modelinin en iyi sonucu 2,915 kWh oldu ve baseline'ın gerisinde kaldı. HistGradientBoosting modelinin en iyi MAE değeri 3,364 kWh çıktı. Daha karmaşık modellerin daha iyi sonuç vermesini bekliyordum; fakat bu kısa veri döneminde en iyi sonuç basit haftalık kopyalama yönteminden geldi."
    )]
    story += [P(
        "Ağaç modelinde 16 küçük hiperparametre kombinasyonu denedim. Amaç çok geniş bir tarama yapmak değil, modelin farklı ayarlardaki davranışını görmekti. Model seçiminde önce MAE'ye, sonra RMSE'ye baktım. Yüksek tüketimli günlerdeki hata ve modelin açıklanabilir olması da seçimde etkili oldu."
    )]

    story += section("10. Final test sonuçları")
    final = t["final"].copy().round(4)
    wanted = [c for c in ["model", "MAE_kWh", "RMSE_kWh", "WAPE_percent", "mean_error_kWh", "high_consumption_MAE_kWh", "low_consumption_MAE_kWh", "baseline_improvement_percent"] if c in final.columns]
    final = final[wanted]
    final.columns = ["Model", "MAE", "RMSE", "WAPE (%)", "Ort. hata", "Yüksek gün MAE", "Düşük gün MAE", "Baseline iyileşmesi (%)"][: len(final.columns)]
    story += [dataframe_table(final, [3.3 * cm] + [1.9 * cm] * (len(final.columns) - 1), 6.7)]
    story += [P(
        "Seçilen model baseline'ın kendisi olduğu için baseline'a göre iyileşme %0'dır. Ortalama hata +0,643 kWh çıktı. Hata gerçek eksi tahmin olarak hesaplandığı için model genel olarak biraz düşük tahmin etmiştir. Fakat yüksek tüketimli günlerde MAE 9,933 kWh'a ulaştı. Yani genel ortalama tek başına pik günlerdeki sorunu göstermiyor."
    )]
    story += report_image("09_final_test_actual_vs_prediction.png", "Şekil 9. Final test gerçek ve tahmin değerleri. Model haftalık örüntüyü izler ancak ani sıçramaları gecikmeli olarak başka bir güne taşır.")

    story += section("11. Hata analizi ve vaka incelemeleri")
    story += report_image("12_final_test_errors_over_time.png", "Şekil 10. Hataların zaman içindeki değişimi. Pozitif değer düşük, negatif değer yüksek tahmindir. Büyük hatalar dönem içinde kümelenmemiş; tekil rejim değişimlerinde oluşmuştur.")
    story += report_image("10_final_test_error_analysis.png", "Şekil 11. Hata dağılımı ve tüketim seviyesi ilişkisi. Yüksek gerçek tüketimlerde düşük tahmin hataları büyümektedir.")
    cases = t["cases"][["case_type", "day", "actual_kwh", "prediction_kwh", "error_kwh", "absolute_percentage_error"]].copy()
    cases.columns = ["Vaka", "Tarih", "Gerçek", "Tahmin", "Hata", "Mutlak yüzde hata"]
    for col in ["Gerçek", "Tahmin", "Hata", "Mutlak yüzde hata"]:
        cases[col] = pd.to_numeric(cases[col]).round(2)
    story += [dataframe_table(cases, [4.2 * cm, 3.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 3.2 * cm])]
    story += [P(
        "En yüksek tüketim 13 Mayıs'ta 24,28 kWh oldu. Model bu günü 9,77 kWh düşük tahmin etti. En düşük tüketim 20 Mayıs'ta 9,32 kWh iken model yedi gün önceki yüksek değeri kopyalayıp 24,28 kWh tahmin verdi. En büyük pozitif hata 26 Mayıs'ta +11,09 kWh, en büyük negatif hata ise 20 Mayıs'ta -14,96 kWh oldu. Bu örnekler, haftalık düzen bozulduğunda lag-7 yönteminin zorlandığını açıkça gösteriyor."
    )]

    story += section("12. Özellik etkisi ve model yorumu")
    story += [P(
        "Final Naive lag-7 modelinde yalnızca yedi gün önceki tüketim kullanılıyor. Bu nedenle modelin nasıl karar verdiğini açıklamak kolaydır. Ayrıca ağaç modelinin hangi özelliklerden yararlandığını görmek için doğrulama verisinde permutation importance hesapladım. Bu inceleme final model seçimini değiştirmek için yapılmadı."
    )]
    story += report_image("11_tree_permutation_importance.png", "Şekil 12. Alternatif ağaç modeli permutation importance. rolling_mean_3, lag_7 ve rolling_mean_7 en yüksek ortalama katkıya sahiptir. Geniş hata çubukları küçük doğrulama örneklemi nedeniyle kararsızlığı gösterir.")
    importance = t["importance"].head(10).copy().round(4)
    importance.columns = ["Özellik", "Ortalama önem", "Standart sapma"]
    story += [dataframe_table(importance, [8 * cm, 4.3 * cm, 4.3 * cm])]
    story += [P(
        "Bazı değişkenlerde önem değeri negatif çıktı. Bu, o değişkenlerin bu küçük doğrulama döneminde performansı iyileştirmediğini gösteriyor. Bu sonuçları nedensel bir etki olarak yorumlamıyorum."
    )]

    story += section("13. Operasyonel öneri ve sınırlılıklar")
    story += subsection("Tesis yöneticisi için bir sayfalık kullanım özeti")
    for text in [
        "Tahmini okuma: yayımlanan kWh değeri, yedi gün önceki aynı günün cihaz tüketimine dayanan ertesi gün referansıdır.",
        "Beklenen hata: test MAE'si 3,764 kWh'dir; tipik bir günde tahminin gerçek değerden bu büyüklükte sapması beklenebilir. Pik günlerde hata yaklaşık 10 kWh'a çıkabilir.",
        "Yüksek tüketim kontrolü: çalışma programı, toplantı/ziyaret yoğunluğu, planlı bakım, klima ve büyük cihazların programı ayrıca kontrol edilmelidir.",
        "Tahminin yayımlanmayacağı durum: son yedi günlük geçmiş eksikse, günlük kapsama %100 değilse, zaman damgaları tekrarlıysa, birim veya sensör değişimi varsa tahmin durdurulmalıdır.",
        "İzleme: gerçek ve tahmin günlük kaydedilmeli; son 30 günlük kayan MAE/WAPE izlenmelidir. WAPE sürekli %30'u aşarsa yeniden değerlendirme başlatılmalıdır.",
        "Yeniden değerlendirme: aylık performans kontrolü, en az üç ayda bir model karşılaştırması ve veri/operasyon değişikliğinde erken inceleme önerilir.",
    ]:
        story += [bullet(text)]
    story += [P(
        "Sınırlılıklar: veri yalnızca yaklaşık dört buçuk ayı kapsar; doğrulama ve test kümeleri küçüktür. Resmi tatil, doluluk, çalışan sayısı ve cihaz programı yoktur. Sonuçlar farklı binalara doğrudan genellenemez. Sistem otomatik ekipman veya mali karar vermemelidir."
    )]

    story += section("14. Sonuç ve sonraki adımlar")
    story += [P(
        "Bu projede ham veriden günlük tabloya, özellik üretiminden final teste kadar tekrar çalıştırılabilir bir akış oluşturdum. Basit lag-7 yönteminin daha karmaşık modellerden iyi çıkması benim için çalışmanın önemli sonuçlarından biri oldu. Yine de test dönemindeki büyük pik hataları nedeniyle bu yöntemin kritik kararlar için tek başına kullanılmasını uygun bulmuyorum."
    )]
    for text in [
        "En az bir yıllık veri toplayarak mevsim ve tatil çeşitliliğini artırmak.",
        "Doluluk, çalışma takvimi, planlı ekipman kullanımı ve tahmin edilen hava bilgisini eklemek.",
        "Kayan pencere doğrulamasıyla dönemsel kararlılığı ölçmek.",
        "Pik günler için ayrı anomali/risk sinyali geliştirmek.",
        "Tahmin yanında belirsizlik aralığı yayımlamak.",
    ]:
        story += [bullet(text)]

    story += [PageBreak()]
    story += section("Ek A. Çalıştırma talimatı ve yeniden üretilebilirlik")
    story += [P("Proje kökünde aşağıdaki sıra izlenir:")]
    for text in [
        "python -m venv .venv",
        ".venv\\Scripts\\activate",
        "python -m pip install -r requirements.txt",
        "notebooks/01_data_quality.ipynb - Restart Kernel and Run All",
        "notebooks/02_eda_features.ipynb - Restart Kernel and Run All",
        "notebooks/03_modeling_evaluation.ipynb - Restart Kernel and Run All",
        "python src/generate_report.py",
    ]:
        story += [bullet(text)]
    versions = pd.DataFrame(
        [
            ["Python", "3.13.15"],
            ["İşletim sistemi", platform.platform()],
            ["pandas", "3.1.2"],
            ["NumPy", "2.5.5"],
            ["Matplotlib", "3.11.2"],
            ["Seaborn", "0.13.2"],
            ["scikit-learn", "1.10.0"],
            ["SciPy", "1.18.1"],
            ["openpyxl", "3.1.5"],
        ],
        columns=["Paket/ortam", "Sürüm"],
    )
    story += [dataframe_table(versions, [6 * cm, 10.7 * cm])]
    story += [P(
        "Ham veri teslim edilmiyorsa UCI sayfasından energydata_complete.csv indirilip data/raw/ klasörüne yerleştirilmelidir. Notebook'lar proje kökü veya notebooks klasöründen çalıştırılabilir."
    )]

    story += section("Ek B. Deney kayıtları")
    ridge_summary = t["ridge"].head(6)[["feature_set", "alpha", "MAE_kWh", "RMSE_kWh", "WAPE_percent", "training_seconds"]].copy().round(4)
    ridge_summary.columns = ["Ridge özellik seti", "Alpha", "MAE", "RMSE", "WAPE", "Süre (sn)"]
    story += subsection("En iyi Ridge deneyleri")
    story += [dataframe_table(ridge_summary, [5 * cm, 2 * cm, 2.1 * cm, 2.1 * cm, 2.3 * cm, 2.4 * cm])]
    tree_summary = t["tree"].head(6)[["learning_rate", "max_leaf_nodes", "min_samples_leaf", "l2_regularization", "MAE_kWh", "RMSE_kWh", "training_seconds"]].copy().round(4)
    tree_summary.columns = ["Öğrenme", "Yaprak", "Min örnek", "L2", "MAE", "RMSE", "Süre (sn)"]
    story += subsection("En iyi ağaç deneyleri")
    story += [dataframe_table(tree_summary, [2.4 * cm] * 7, 6.7)]

    story += [PageBreak()]
    story += section("Ek C. Agent sistemine geçiş planı")
    story += [P(
        "Mevcut projeyi bir agent sistemine dönüştürürken ilk hedefim doğrudan otomasyon yapmak olmazdı. Önce yeni veriyi düzenli kontrol eden, tahmini güncelleyen ve olağan dışı durumları tesis yöneticisine açıklayan bir yardımcı sistem kurardım. Kritik kararlar yine yetkili kişide kalırdı."
    )]
    for heading, text in [
        ("Agent görevleri", "Agent yeni gelen ölçümlerin tarihini, birimini ve günlük kapsamasını kontrol ederdi. Kontroller geçerse günlük tabloyu günceller, tahmin üretir ve önceki tahminlerin hatasını hesaplar. Olağan dışı bir değer gördüğünde kısa bir açıklamayla yöneticiyi bilgilendirirdi."),
        ("İnsan onayında kalacak görevler", "Ekipman açma veya kapatma, enerji satın alma, bütçe değiştirme ve bakım emri oluşturma gibi işlemleri agent'a bırakmazdım. Bu işlemler yalnızca yetkili kişinin onayıyla yapılırdı."),
        ("Veri ve araçlar", "Enerji sayacına ek olarak bina yönetim sistemi, hava tahmini, resmi tatil takvimi ve mümkünse doluluk bilgisi kullanılabilirdi. Veriler bir zaman serisi veritabanında tutulur; Python tahmin servisi ve basit bir izleme ekranı üzerinden takip edilirdi."),
        ("Modelin rolü", "Model yalnızca beklenen tüketimi üretirdi. Son kararı model vermezdi. Agent tahmini; veri kalitesi, son günlerdeki hata ve belirlenen iş kurallarıyla birlikte değerlendirirdi."),
        ("İzleme", "Günlük ölçüm sayısı, eksik ve tekrarlı zaman damgaları, son 30 günlük MAE/WAPE ve yüksek tüketim günlerindeki hata izlenirdi. Performans belirlenen sınırı aşarsa tahmin yayını durdurulup inceleme istenirdi."),
        ("Güvenlik", "Her öneri kullanılan veri, model sürümü, zaman ve kısa gerekçeyle kaydedilirdi. Agent kritik ekipmanlara doğrudan komut gönderemezdi. Yetki kontrolü ve insan onayı zorunlu olurdu."),
        ("Öneri üretmeme koşulları", "Son yedi günlük geçmiş eksikse, günlük kapsama yetersizse, sensör veya birim değişimi doğrulanmamışsa, veri gecikmişse ya da modelin son dönem performansı bozulmuşsa sistem öneri üretmezdi."),
        ("Aşamalar", "İlk aşamada sistemi yalnızca tahmin kaydı yapan gölge modda çalıştırırdım. Daha sonra insan onaylı öneri ekranına geçerdim. Küçük bir kullanıcı grubuyla pilot yapıp hatalı senaryoları test ettikten sonra güvenlik kontrolleri tamamlanırsa üretime alırdım."),
    ]:
        story += subsection(heading)
        story += [P(text)]
    story += [P("Temel ilke: Agent gerekçeli öneri sunar; kritik tesis kararı ve uygulama sorumluluğu insanda kalır.", "CalloutTR")]

    story += section("Kaynakça")
    story += [P(
        "Candanedo, L. (2017). Appliances Energy Prediction [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5VC8G"
    )]
    story += [P(
        "Candanedo, L. M., Feldheim, V., & Deramaix, D. (2017). Data driven prediction models of energy use of appliances in a low-energy house. Energy and Buildings, 140, 81-97."
    )]
    story += [P("UCI veri seti lisansı: Creative Commons Attribution 4.0 International (CC BY 4.0).")]
    return story


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.5 * cm,
        title="Akıllı Ofis Enerji Tahmini Proje Raporu",
        author="Tuğçe",
        subject="Günlük enerji tüketimi tahmini ve operasyonel değerlendirme",
    )
    document.build(build_story(), onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Rapor oluşturuldu: {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
