import os
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

URL = "https://www.qfxcinemas.com/"
TARGET_MOVIE = "eetha"


def send_telegram(message: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    r = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": message, "disable_web_page_preview": False},
        timeout=15,
    )
    print(f"Telegram API status: {r.status_code}")


def check_qfx():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(6000)

            if page.locator("text=KATHMANDU").count() > 0:
                try:
                    page.locator("text=KATHMANDU").first.click(timeout=3000)
                    page.wait_for_timeout(2000)
                except Exception:
                    pass

            visible_text = page.inner_text("body").lower()

            quick_buy_text = ""
            if page.locator("text=QUICK BUY").count() > 0:
                try:
                    page.locator("text=QUICK BUY").first.click(timeout=3000)
                    page.wait_for_timeout(2000)
                    quick_buy_text = page.inner_text("body").lower()
                except Exception:
                    pass

            if TARGET_MOVIE in visible_text or TARGET_MOVIE in quick_buy_text:
                send_telegram(
                    "🚨 AVENGERS: DOOMSDAY ADVANCE BOOKING IS LIVE ON QFX!\n\n"
                    "Now visible under Now Showing / Quick Buy.\n"
                    f"Book immediately: {URL}"
                )
                print("ALERT SENT: Avengers: Doomsday is live!")
            else:
                print("Still only in Coming Soon.")

        except Exception as e:
            print(f"Error checking QFX: {e}")

        browser.close()


if __name__ == "__main__":
    check_qfx()
