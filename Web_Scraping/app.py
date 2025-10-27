import streamlit as st
import pandas as pd
import os
import plotly.express as px
import io
import numpy as np
from datetime import datetime

# Dosya yolunu dinamik olarak belirle
# Bu satır, uygulamanın, kendisinin bulunduğu dizindeki dosyayı bulmasını sağlar.
file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "urun_listesi.csv")

# --- Özel CSS Kodları ---
st.markdown("""P
<style>
.stDownloadButton > button {
    background-color: #28a745; 
    color: white; 
    border: none;
    padding: 10px 20px;
    text-align: center;
    text-decoration: none;
    display: inline-block;
    font-size: 16px;
    margin: 4px 2px;
    cursor: pointer;
    border-radius: 8px;
    transition-duration: 0.4s;
}

.stDownloadButton > button:hover {
    background-color: #218838;
}

@media (max-width: 768px) {
    .stDownloadButton > button {
        width: 100%;
    }
}

div.stMetric > div {
    background-color: #f8f9fa;
    border: 1px solid #e9ecef;
    border-radius: 5px;
    padding: 10px;
}

.main .block-container {
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="Cimri Fiyat Karşılaştırma", layout="centered")
st.title("Cimri.com Fiyat Karşılaştırma Uygulaması")
st.write("Aşağıdaki menülerden bir kategori ve ürün seçerek en uygun fiyatı, fiyat geçmişini ve satıcısını bulabilirsiniz.")

# Veriyi oku
if os.path.exists(file_path):
    try:
        df = pd.read_csv(file_path)
        df.dropna(subset=['price'], inplace=True)
        df['price'] = pd.to_numeric(df['price'])
        st.success("Veri başarıyla yüklendi!")
    except pd.errors.EmptyDataError:
        st.error("Veri dosyası ('urun_listesi.csv') boş. Lütfen 'main.py' kodunu tekrar çalıştırın.")
        df = pd.DataFrame()
    except Exception as e:
        st.error(f"Dosya okunurken bir hata oluştu: {e}")
        df = pd.DataFrame()
else:
    st.error(f"Veri dosyası ('{file_path}') bulunamadı. Lütfen önce 'main.py' kodunu çalıştırın veya dosya yolunu kontrol edin.")
    df = pd.DataFrame()

# Kategori ve ürün seçimi
if not df.empty:
    st.markdown("---")
    
    categories = sorted(df['category'].unique())
    selected_category = st.selectbox("Kategori Seçin:", ["Kategori Seçiniz..."] + categories)

    if selected_category and selected_category != "Kategori Seçiniz...":
        filtered_products_df = df[df['category'] == selected_category]
        unique_products_in_category = sorted(filtered_products_df['product_name'].unique())
        
        selected_product = st.selectbox("Ürün Seçin:", ["Ürün Seçiniz..."] + unique_products_in_category)
        
        if selected_product != "Ürün Seçiniz...":
            final_filtered_df = df[df['product_name'] == selected_product].sort_values(by='timestamp', ascending=False)
            
            # --- Sekmeler ---
            tab1, tab2, tab3 = st.tabs(["Fiyat Analizi", "Satıcı Rekabeti", "Anomali Tespiti"])
            
            with tab1:
                # --- Fiyat Grafiği Oluşturma ---
                st.subheader(f"'{selected_product}' Fiyat Değişimi")

                final_filtered_df['date'] = pd.to_datetime(final_filtered_df['timestamp']).dt.date
                
                daily_prices = final_filtered_df.groupby('date')['price'].agg(['min', 'mean']).reset_index()
                daily_prices.columns = ['date', 'En Düşük Fiyat', 'Ortalama Fiyat']

                if not daily_prices.empty:
                    fig = px.line(daily_prices, x='date', y=['En Düşük Fiyat', 'Ortalama Fiyat'], title=f"{selected_product} Fiyat Grafiği")
                    fig.update_layout(xaxis_title="Tarih", yaxis_title="Fiyat (TL)")
                    st.plotly_chart(fig, use_container_width=True)
                    
                    col_met1, col_met2, col_met3 = st.columns(3)
                    with col_met1:
                        st.metric("Tüm Zamanların En Düşük Fiyatı", f"{final_filtered_df['price'].min():,.2f} TL")
                    with col_met2:
                        st.metric("Tüm Zamanların En Yüksek Fiyatı", f"{final_filtered_df['price'].max():,.2f} TL")
                    with col_met3:
                        st.metric("Tüm Zamanların Ortalama Fiyatı", f"{final_filtered_df['price'].mean():,.2f} TL")
                else:
                    st.info("Bu ürün için yeterli tarihsel veri bulunamadı.")
                
                # --- Genel En Uygun Fiyat ve Diğer Satıcılar (ve FOTOĞRAF) ---
                st.markdown("---")
                if not final_filtered_df.empty:
                    min_price_product = final_filtered_df.loc[final_filtered_df['price'].idxmin()]
                    
                    st.subheader(f"'{selected_product}' İçin Şu An En Uygun Fiyat")

                    product_image_url = min_price_product['image_url']
                    col1, col2 = st.columns([1, 2])
                    
                    with col1:
                        if product_image_url != "N/A":
                            st.image(product_image_url, width=150)
                    
                    with col2:
                        price_col, seller_col = st.columns(2)
                        with price_col:
                            formatted_min_price = f"{min_price_product['price']:,.2f} TL".replace('.', 'x').replace(',', '.').replace('x', ',')
                            st.metric("En Düşük Fiyat", formatted_min_price)
                            st.write(f"**Ürün Adı:** {min_price_product['product_name']}")
                            st.write(f"**Veri Tarihi:** {pd.to_datetime(min_price_product['timestamp']).strftime('%Y-%m-%d %H:%M')}")
                        with seller_col:
                            st.metric("En Uygun Satıcı", min_price_product['store_name'])
                            
                            rating_col_name = 'product_rating' if 'product_rating' in final_filtered_df.columns else 'seller_rating'
                            st.write(f"**Ürün Puanı:** {min_price_product[rating_col_name]}")

                    with st.expander("Diğer Satıcıların Fiyatlarını Göster"):
                        other_prices = final_filtered_df.sort_values(by='price', ascending=True)
                        
                        rating_col_name = 'product_rating' if 'product_rating' in other_prices.columns else 'seller_rating'
                        other_prices_display = other_prices[['store_name', 'price', rating_col_name]].copy()
                        other_prices_display.rename(columns={rating_col_name: 'Ürün Puanı'}, inplace=True)
                        other_prices_display['price'] = other_prices_display['price'].apply(lambda x: f"{x:,.2f}".replace('.', 'x').replace(',', '.').replace('x', ',') if pd.notna(x) else "N/A")
                        st.dataframe(other_prices_display, hide_index=True, use_container_width=True)

                    st.markdown("---")
                    st.subheader("Verileri Dışa Aktar")
                    
                    def to_excel(df_to_export):
                        output = io.BytesIO()
                        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                            df_to_export.to_excel(writer, index=False, sheet_name='Veriler')
                        processed_data = output.getvalue()
                        return processed_data
                    
                    rating_col_name_excel = 'product_rating' if 'product_rating' in final_filtered_df.columns else 'seller_rating'
                    excel_columns = ['product_name', 'store_name', 'price', 'old_price', 'product_url', 'store_url', rating_col_name_excel, 'timestamp', 'image_url']
                    excel_data = to_excel(final_filtered_df[excel_columns])
                    
                    st.download_button(
                        label="Excel Olarak İndir",
                        data=excel_data,
                        file_name=f"{selected_product}_fiyat_analizi.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            with tab2:
                # --- Satıcı Rekabet Analizi Sekmesi ---
                st.subheader("Satıcı Fiyat Politikaları")
                
                final_filtered_df['timestamp'] = pd.to_datetime(final_filtered_df['timestamp'])
                
                # Satıcıların ortalama, min, max fiyatlarını hesapla
                seller_summary = final_filtered_df.groupby('store_name')['price'].agg(['mean', 'min', 'max']).reset_index()
                seller_summary.columns = ['Satıcı', 'Ortalama Fiyat', 'En Düşük Fiyat', 'En Yüksek Fiyat']
                seller_summary['Ortalama Fiyat'] = seller_summary['Ortalama Fiyat'].round(2)
                
                st.markdown("##### Satıcı Fiyat Özetleri")
                st.dataframe(seller_summary, hide_index=True, use_container_width=True)
                
                # Fiyat değişim grafiği (son 5 gün)
                st.markdown("---")
                st.markdown("##### Son 5 Günlük Fiyat Trendleri")
                last_5_days_df = final_filtered_df[final_filtered_df['timestamp'] >= (datetime.now() - pd.DateOffset(days=5))]
                
                if not last_5_days_df.empty:
                    seller_daily_prices = last_5_days_df.groupby([pd.Grouper(key='timestamp', freq='D'), 'store_name'])['price'].min().reset_index()
                    seller_daily_prices.rename(columns={'timestamp': 'Tarih', 'store_name': 'Satıcı', 'price': 'Fiyat'}, inplace=True)
                    
                    fig_sellers = px.line(
                        seller_daily_prices,
                        x='Tarih',
                        y='Fiyat',
                        color='Satıcı',
                        title=f"Son 5 Günlük '{selected_product}' Satıcı Fiyat Trendleri"
                    )
                    fig_sellers.update_layout(yaxis_title="Fiyat (TL)")
                    st.plotly_chart(fig_sellers, use_container_width=True)
                else:
                    st.info("Bu ürün için son 5 güne ait satıcı fiyat verisi bulunamadı.")
            
            with tab3:
                # --- Anomali Tespiti Sekmesi (Z-Score Bazlı) ---
                st.subheader("Fiyat Anomali Tespiti")
                
                df_to_check = final_filtered_df.copy()
                df_to_check['price_zscore'] = np.abs((df_to_check['price'] - df_to_check['price'].mean()) / df_to_check['price'].std())
                
                anomalies = df_to_check[df_to_check['price_zscore'] > 3] # Z-score 3 ve üzeri olanları anomali kabul eder
                
                if not anomalies.empty:
                    st.warning("Tespit edilen anomali değerler olabilir!")
                    st.dataframe(anomalies[['store_name', 'price', 'timestamp']].sort_values('price'), hide_index=True, use_container_width=True)
                else:
                    st.success("Anormal bir fiyatlandırma tespit edilmedi.")