import asyncio
import os
import requests
from telegram import Bot

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])
EXTRA_PER_GRAM_EGP = 0.0


def get_accurate_egp_gold():
    gold_urls = [
        "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/xau.json",
        "https://latest.currency-api.pages.dev/v1/currencies/xau.json",
    ]
    fx_urls = [
        "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json",
        "https://latest.currency-api.pages.dev/v1/currencies/usd.json",
    ]

    ounce_usd = None
    for url in gold_urls:
        try:
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            val = r.json().get("xau", {}).get("usd")
            if val:
                ounce_usd = float(val)
                break
        except Exception:
            continue

    usd_to_egp = None
    for url in fx_urls:
        try:
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            val = r.json().get("usd", {}).get("egp")
            if val:
                usd_to_egp = float(val)
                break
        except Exception:
            continue

    if not ounce_usd or not usd_to_egp:
        raise RuntimeError("تعذر جلب سعر الأونصة أو سعر صرف الدولار مقابل الجنيه.")

    gram_24_egp = (ounce_usd / 31.1035) * usd_to_egp + EXTRA_PER_GRAM_EGP
    gram_21_egp = gram_24_egp * (21 / 24)
    gram_18_egp = gram_24_egp * (18 / 24)
    gold_pound_egp = gram_21_egp * 8

    return {
        "ounce_usd": ounce_usd,
        "usd_to_egp": usd_to_egp,
        "g24": gram_24_egp,
        "g21": gram_21_egp,
        "g18": gram_18_egp,
        "pound": gold_pound_egp,
    }


async def main():
    bot = Bot(token=BOT_TOKEN)
    d = get_accurate_egp_gold()
    message = (
        "✨ *تحديث أسعار الذهب بالجنيه (كل 30 دقيقة)* ✨\n\n"
        f"💵 سعر صرف الدولار المرجعي: *{d['usd_to_egp']:,.2f}* ج.م\n"
        f"🌐 الأونصة عالميًا: *${d['ounce_usd']:,.2f}*\n\n"
        f"🔸 عيار 24: *{d['g24']:,.2f}* ج.م / جم\n"
        f"🔸 عيار 21: *{d['g21']:,.2f}* ج.م / جم\n"
        f"🔸 عيار 18: *{d['g18']:,.2f}* ج.م / جم\n"
        f"🪙 الجنيه الذهب (8 جم عيار 21): *{d['pound']:,.2f}* ج.م"
    )
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="Markdown")


if __name__ == "__main__":
    asyncio.run(main())
