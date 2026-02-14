import requests
import time
import pandas as pd
import numpy as np

# --- KİMLİK BİLGİLERİ ---
TOKEN = "7976171204:AAGulx4lOcDgVzDv0cA3Xsg2N2jkG0eKhCY"
CHAT_ID = "7355862367"

def mesaj_gonder(mesaj):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        params = {"chat_id": CHAT_ID, "text": mesaj}
        requests.get(url, params=params)
    except Exception as e:
        print(f"Mesaj gönderme hatası: {e}")

def veri_cek(symbol, interval):
    try:
        url = f"https://fapi.binance.com/fapi/v1/klines?symbol={symbol}&interval={interval}&limit=100"
        data = requests.get(url).json()
        df = pd.DataFrame(data, columns=['time', 'open', 'high', 'low', 'close', 'vol', 'close_time', 'qav', 'num_trades', 'taker_base', 'taker_quote', 'ignore'])
        return df.astype(float)
    except:
        return None

def strateji_kontrol(symbol):
    # 4 Saatlik ve 15 Dakikalık verileri al
    df_4h = veri_cek(symbol, "4h")
    df_15m = veri_cek(symbol, "15m")
    
    if df_4h is None or df_15m is None:
        return

    # --- PİVOT ÜÇGEN MANTIĞI (Pivothigh/low) ---
    # Son 10 barın en yükseği/düşüğü (Senin 10-10 kuralın gibi)
    current_price = df_15m['close'].iloc[-1]
    h4_high = df_4h['high'].iloc[-2] # 4H Zirve
    h4_low = df_4h['low'].iloc[-2]   # 4H Dip
    
    # Yukarı Yönlü Şart: Fiyat 4H zirveyi yukarı kırarsa (Yeşil Üçgen Onayı gibi)
    if current_price > h4_high:
        mesaj_gonder(f"Patron {symbol} Coinde yukarı yönlü şart oluştu. İnceler misin?")
        return True

    # Aşağı Yönlü Şart: Fiyat 4H dibi aşağı kırarsa (Kırmızı Üçgen Onayı gibi)
    elif current_price < h4_low:
        mesaj_gonder(f"Patron {symbol} Coinde aşağı yönlü şart oluştu. İnceler misin?")
        return True

    return False

# --- ANA DÖNGÜ ---
print("Sistem Başlatıldı... Patron tetikte!")
mesaj_gonder("Sistem Başlatıldı... Gözüm piyasada Patron!")

while True:
    try:
        # En hacimli 50 coini bul
        ticker_info = requests.get("https://fapi.binance.com/fapi/v1/ticker/24hr").json()
        sorted_symbols = sorted(ticker_info, key=lambda x: float(x['quoteVolume']), reverse=True)
        top_50 = [item['symbol'] for item in sorted_symbols if item['symbol'].endswith('USDT')][:50]

        for coin in top_50:
            strateji_kontrol(coin)
            time.sleep(0.5) # Binance'i yormayalım

        print("Bir tur tarama tamamlandı. 5 dakika bekleniyor...")
        time.sleep(300) # 5 dakikada bir tarar
    except Exception as e:
        print(f"Hata: {e}")
        time.sleep(60)
