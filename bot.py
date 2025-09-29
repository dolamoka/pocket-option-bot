import json
import time
import numpy as np
import talib
from websocket import create_connection
from telegram import Bot

# إعدادات البوت
TELEGRAM_TOKEN = "8380179787:AAF9cjpvovkQpgxsKP9W6gp71oZTzoBp2Vo"
CHAT_ID = 7555062484

bot = Bot(token=TELEGRAM_TOKEN)

# دالة إرسال الإشارة
def send_signal(signal_type, price, timestamp):
    message = f"📊 إشارة جديدة:\n🔹 نوع الإشارة: {signal_type}\n🔹 السعر: {price}\n🔹 الوقت: {timestamp}"
    bot.send_message(chat_id=CHAT_ID, text=message)

# دالة التحليل الفني
def analyze_market(prices):
    if len(prices) < 30:
        return None
    prices_array = np.array(prices)
    rsi = talib.RSI(prices_array, timeperiod=14)[-1]
    macd, signal_line, hist = talib.MACD(prices_array, fastperiod=12, slowperiod=26, signalperiod=9)
    macd_last = macd[-1]
    signal_last = signal_line[-1]

    if rsi < 30 and macd_last > signal_last:
        return "شراء"
    elif rsi > 70 and macd_last < signal_last:
        return "بيع"
    return None

# الدالة الرئيسية
def main():
    prices = []

    # رابط WebSocket غير رسمي (مؤقت كمثال — يحتاج تحديث حقيقي من Pocket Option)
    ws_url = "wss://api.pocketoption.com/marketdata"

    try:
        ws = create_connection(ws_url)
        print("✅ تم الاتصال بسيرفر البيانات")
    except Exception as e:
        print("❌ خطأ في الاتصال:", e)
        return

    while True:
        try:
            result = json.loads(ws.recv())
            price = result.get("price")
            if price:
                prices.append(float(price))

            if len(prices) > 100:
                prices.pop(0)

            signal = analyze_market(prices)
            if signal:
                send_signal(signal, prices[-1], time.strftime("%H:%M:%S"))

            time.sleep(1)

        except Exception as e:
            print("❌ خطأ:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
