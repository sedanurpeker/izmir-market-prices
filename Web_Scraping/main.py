import requests
from bs4 import BeautifulSoup
import time
import random
from datetime import datetime
import pandas as pd
import os
import json

def scrape_cimri_products(category_name, page_count=3):
    """
    Cimri.com'dan belirli bir ürün kategorisinin verilerini çeken fonksiyon.
    """
    all_products = []
    base_url = f"https://www.cimri.com/{category_name}"
    
    for page_number in range(1, page_count + 1):
        page_url = f"{base_url}?page={page_number}"
        
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        ]
        headers = {"User-Agent": random.choice(user_agents)}

        print(f"Sayfa {page_number} verileri çekiliyor...")
        try:
            response = requests.get(page_url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            product_cards = soup.find_all("article", class_="dWBEz")
            
            if not product_cards:
                print(f"Sayfa {page_number} için ürün bulunamadı. Scraping durduruluyor.")
                break
            
            for card in product_cards:
                product_info = {}
                title_element = card.find("h3")
                product_info["product_name"] = title_element.text.strip() if title_element else "N/A"
                
                product_url_element = card.find("a", class_="p2aw_")
                product_info["product_url"] = "https://www.cimri.com" + product_url_element["href"] if product_url_element and "href" in product_url_element.attrs else "N/A"
                
                image_element = card.find("img", class_="p2aw_")
                product_info["image_url"] = image_element["src"] if image_element and "src" in image_element.attrs else "N/A"
                
                brand_element = card.find("a", class_="p2aw_")
                product_info["brand"] = brand_element.find("span", class_="ZmB1n").text.strip() if brand_element and brand_element.find("span", class_="ZmB1n") else "N/A"

                product_rating_score = 0.0
                rating_container = card.find("div", class_="WgyVW")
                if rating_container:
                    score_element = rating_container.find("span")
                    if score_element:
                        try:
                            product_rating_score = float(score_element.text.strip().replace(',', '.'))
                        except (ValueError):
                            product_rating_score = 0.0
                
                all_stores_info = []
                store_price_divs = card.find_all("div", class_="ZvRbD")

                for store_div in store_price_divs:
                    store_data = {}
                    price_element = store_div.find("p", class_="tnwdh")
                    price_text = price_element.text.strip() if price_element else "N/A"
                    store_data["price"] = price_text.replace(" TL", "").replace(".", "").replace(",", ".")
                    
                    old_price_element = store_div.find("span", class_="W0898")
                    store_data["old_price"] = old_price_element.text.strip().replace(" TL", "").replace(".", "").replace(",", ".") if old_price_element else "N/A"

                    store_name_element = store_div.find("img")
                    store_data["store_name"] = store_name_element["alt"] if store_name_element and "alt" in store_name_element.attrs else "N/A"
                    
                    store_url_element = store_div.find("a", class_="p2aw_")
                    store_data["store_url"] = "https://www.cimri.com" + store_url_element["href"] if store_url_element and "href" in store_url_element.attrs else "N/A"
                    
                    store_data["product_rating"] = product_rating_score
                    all_stores_info.append(store_data)
                
                product_info["stores"] = all_stores_info
                product_info["timestamp"] = datetime.now().isoformat()
                product_info["category"] = category_name
                all_products.append(product_info)
            
            time.sleep(random.uniform(1, 3))
        
        except requests.exceptions.RequestException as e:
            print(f"Sayfa {page_number} çekilirken bir istek hatası oluştu: {e}")
            break
        except Exception as e:
            print(f"Beklenmedik bir hata oluştu: {e}")
            break
            
    return all_products

def clean_and_transform_data(raw_data):
    """
    Ham scraping verisini temizler ve yapılandırır.
    """
    cleaned_data = []
    for product in raw_data:
        cleaned_product = product.copy()
        cleaned_stores = []
        for store in product["stores"]:
            cleaned_store = store.copy()
            try:
                cleaned_store["price"] = float(store["price"])
            except (ValueError, TypeError):
                cleaned_store["price"] = None
            try:
                cleaned_store["old_price"] = float(store["old_price"])
            except (ValueError, TypeError):
                cleaned_store["old_price"] = None
            cleaned_stores.append(cleaned_store)
        cleaned_product["stores"] = cleaned_stores
        cleaned_data.append(cleaned_product)
    return cleaned_data

def save_data_to_csv(data, filename="urun_listesi.csv"):
    """
    Temizlenmiş veriyi tek bir DataFrame'e dönüştürüp CSV dosyasına ekleyerek kaydeder.
    """
    # Dosya yolunu dinamik olarak belirle
    # Bu satır, dosyanın kodun çalıştırıldığı dizine kaydedilmesini sağlar.
    file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    
    flattened_data = []
    for product in data:
        for store in product['stores']:
            flattened_data.append({
                'product_name': product['product_name'],
                'store_name': store['store_name'],
                'price': store['price'],
                'old_price': store['old_price'],
                'product_rating': store['product_rating'],
                'timestamp': product['timestamp'],
                'category': product['category'],
                'image_url': product['image_url'],
                'product_url': product['product_url'],
                'store_url': store['store_url']
            })
    
    new_df = pd.DataFrame(flattened_data)

    if os.path.exists(file_path):
        try:
            existing_df = pd.read_csv(file_path)
            final_df = pd.concat([existing_df, new_df], ignore_index=True)
            final_df.to_csv(file_path, index=False, mode='w', encoding='utf-8-sig')
            print(f"\nVeriler başarıyla '{file_path}' dosyasına eklendi.")
        except pd.errors.EmptyDataError:
            new_df.to_csv(file_path, index=False, mode='w', encoding='utf-8-sig')
            print(f"\nBoş dosya üzerine veriler başarıyla '{file_path}' dosyasına yazıldı.")
    else:
        new_df.to_csv(file_path, index=False, mode='w', encoding='utf-8-sig')
        print(f"\nYeni dosya oluşturuldu ve veriler başarıyla '{file_path}' dosyasına yazıldı.")


# Ana program akışı
if __name__ == "__main__":
    categories_to_scrape = ["dizustu-bilgisayar", "televizyon", "cep-telefonlari"]
    all_scraped_data = []

    for category in categories_to_scrape:
        print(f"\n--- {category.upper()} KATEGORİSİ İÇİN VERİ ÇEKİLİYOR ---")
        
        scraped_data = scrape_cimri_products(category_name=category, page_count=3)
        
        if scraped_data:
            print(f"\n{category.upper()} KATEGORİSİNDEN TOPLAM {len(scraped_data)} HAM ÜRÜN ÇEKİLDİ.")
            cleaned_data = clean_and_transform_data(scraped_data)
            all_scraped_data.extend(cleaned_data)
        else:
            print(f"\n{category.upper()} KATEGORİSİNDEN VERİ ÇEKİLEMEDİ.")

    if all_scraped_data:
        save_data_to_csv(all_scraped_data)
    else:
        print("\n--- Hiçbir kategoriden veri çekilemedi. ---")