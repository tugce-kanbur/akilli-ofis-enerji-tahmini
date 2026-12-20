# Akıllı Ofis Enerji Tahmini

Bu proje, bir ofisin ertesi günkü günlük cihaz enerji tüketimini geçmiş ölçümlerden tahmin etmek ve sonucu enerji operasyonu açısından yorumlamak için hazırlanmıştır. Çalışmada UCI Machine Learning Repository'deki **Appliances Energy Prediction** veri seti kullanılmıştır.

## Veri kaynağı

- Veri seti: Appliances Energy Prediction
- Kaynak: UCI Machine Learning Repository
- DOI: https://doi.org/10.24432/C5VC8G
- Kullanılan dosya: `energydata_complete.csv`
- Yerel indirme tarihi: 11 Aralık 2026
- Ham ölçüm sıklığı: 10 dakika
- Ham dönem: 11 Ocak 2016 17:00 - 27 Mayıs 2016 18:00

Veri dosyası teslim paketinde bulunmuyorsa UCI sayfasından indirilip `data/raw/energydata_complete.csv` konumuna yerleştirilmelidir. Veri setinin lisans ve atıf koşulları UCI veri seti sayfasından kontrol edilmelidir.

## Proje yapısı

```text
Akilli_Ofis_Enerji_Tahmini/
|-- data/
|   |-- raw/                  # Kaynak CSV
|   `-- processed/            # Günlük ve modelleme tabloları
|-- models/                   # Final model kuralı ve metaverisi
|-- notebooks/
|   |-- 01_data_quality.ipynb
|   |-- 02_eda_features.ipynb
|   `-- 03_modeling_evaluation.ipynb
|-- outputs/
|   |-- figures/
|   |-- predictions/
|   `-- tables/
|-- report/                   # Teslim raporu
|-- requirements.txt
`-- README.md
```

## Analiz akışı

1. `01_data_quality.ipynb`: Veri sözleşmesi, kalite kontrolleri, günlük kapsama ve Wh-kWh dönüşümü.
2. `02_eda_features.ipynb`: Keşifsel analiz, takvim/geçmiş/hava özellikleri ve hedef sızıntısı kontrolü.
3. `03_modeling_evaluation.ipynb`: Kronolojik ayrım, Lag-1/Lag-7 baseline, Ridge, HistGradientBoosting ve Random Forest karşılaştırması, final test ve hata analizi.

Notebook'lar bu sırayla çalıştırılmalıdır. İlk notebook `daily_energy.csv`, ikinci notebook `model_features.csv` üretir; üçüncü notebook bu dosyayı kullanır.

## Kurulum

Windows Komut İstemi veya VS Code terminalinde:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ipykernel install --user --name akilli-ofis-enerji --display-name "Akıllı Ofis Enerji"
```

VS Code'da notebook çekirdeği olarak `.venv` veya **Akıllı Ofis Enerji** seçilmelidir.

## Yeniden çalıştırma

Her notebook için sırasıyla **Restart Kernel and Run All Cells** kullanılmalıdır. Notebook'lar proje kökünden veya `notebooks` klasöründen çalıştırılabilecek biçimde veri yolunu otomatik bulur.

Beklenen temel kontroller:

- Ham veri: 19.735 satır ve 29 kolon
- Tam kapsamalı gün: 136
- Modelleme tablosu: 129 gün
- Kronolojik ayrım: 90 eğitim, 19 doğrulama, 20 test günü
- Final model: Naive lag-7
- Final test: MAE 3,764 kWh; RMSE 5,660 kWh; WAPE %27,51

## Model kararı

Doğrulama dönemindeki MAE değerleri Naive lag-7 için 2,580 kWh, Random Forest için 2,889 kWh, Ridge için 2,915 kWh, Naive lag-1 için 3,071 kWh ve HistGradientBoosting için 3,364 kWh olmuştur. Random Forest diğer makine öğrenmesi modellerinden daha iyi sonuç verse de lag-7 baseline'ını geçememiştir. Bu nedenle final tahmin kuralı, ertesi günün tüketimini yedi gün önceki aynı günün tüketimine eşitlemektir. Model düzenli haftalık örüntülerde faydalı olmakla birlikte ani tüketim sıçramalarında insan kontrolü gerektirir.

## Sınırlılıklar

Veri yaklaşık dört buçuk aylık bir dönemi kapsar. Resmi tatil, doluluk, çalışan sayısı ve çalışma programı gibi değişkenler veri setinde bulunmaz. Çıktılar otomatik ekipman kontrolü veya otomatik mali karar için kullanılmamalıdır.
