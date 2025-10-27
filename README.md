# Cimri Fiyat Karşılaştırma Uygulaması

Bu proje, **Cimri.com** sitesinden belirli kategorilerdeki ürünleri çekip fiyat analizini yapar.  
Toplanan veriler bir CSV dosyasında saklanır ve **Streamlit** arayüzü ile görsel olarak kullanıcıya sunulur.

---

## Özellikler
-  **Otomatik Web Scraping:** Cimri’den dizüstü bilgisayar, televizyon ve cep telefonu verilerini toplar.  
-  **Veri Kaydetme:** Veriler `urun_listesi.csv` dosyasına kaydedilir.  
-  **Streamlit Dashboard:** Fiyat grafikleri, satıcı karşılaştırması ve anomali tespiti yapılır.  
-  **Anomali Tespiti:** Z-Score yöntemiyle aşırı düşük veya yüksek fiyatları işaretler.  
-  **Excel Dışa Aktarma:** Analiz sonuçlarını Excel olarak indirebilirsiniz.

---

##  Kullanılan Teknolojiler
- **Python 3.9+**
- **BeautifulSoup4** – Web scraping için  
- **Pandas / NumPy** – Veri işleme  
- **Plotly Express** – Etkileşimli grafikler  
- **Streamlit** – Web arayüzü  
- **Requests** – HTTP istekleri  

---

## Kurulum ve Çalıştırma

### 1. Gerekli kütüphaneleri yükle:
```bash
pip install -r requirements.txt
```
veya
```bash
pip install streamlit pandas plotly beautifulsoup4 requests numpy
```

### 2. Verileri çek:
```bash
python main.py
```

### 3. Uygulamayı başlat:
```bash
streamlit run app.py
```

| Sekme               | Açıklama                                            |
| ------------------- | --------------------------------------------------- |
| **Fiyat Analizi**   | Ürünün tarihsel fiyat değişimini grafikle gösterir. |
| **Satıcı Rekabeti** | Satıcıların fiyat politikalarını karşılaştırır.     |
| **Anomali Tespiti** | Aşırı fiyat farklılıklarını tespit eder.            |


## Dosya Yapısı
```
 cimri-fiyat-analiz
┣  main.py # Scraper (veri çekici)
┣  app.py # Streamlit uygulaması
┣  urun_listesi.csv # Kaydedilen ürün verileri
┗  README.md
```

 Developer: Sedanur Peker

