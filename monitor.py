import requests
import json
import os
import re

BOT_TOKEN = os.getenv('BOT_TOKEN')
CHAT_ID = os.getenv('CHAT_ID')
ACCOUNTS_FILE = 'accounts.json'

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={
        'chat_id': CHAT_ID,
        'text': text,
        'parse_mode': 'HTML',
        'disable_web_page_preview': True
    }, timeout=10)

def get_latest_tweet(username):
    url = f"https://x.com/{username}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    resp = requests.get(url, headers=headers, timeout=15)

    # text + created_at
    m = re.findall(r'"text":"([^"]+)"[^}]*"legacy":{"created_at":"([^"]+)"', resp.text)
    if not m:
        return None

    text, date = m[0]

    # пробуємо витягнути id твіта
    id_match = re.search(r'"rest_id":"(\d+)"', resp.text)
    if id_match:
        tweet_id = id_match.group(1)
        url = f"https://x.com/{username}/status/{tweet_id}"
    else:
        url = f"https://x.com/{username}"

    # просте розкодування \n
    text = text.replace('\\n', '\n')
    return {'text': text, 'date': date, 'url': url}

def main():
    try:
        with open(ACCOUNTS_FILE, 'r') as f:
            accounts = json.load(f)
    except:
        accounts = []

    changed = False

    for acc in accounts:
        username = acc['username']
        last_id = acc.get('last_tweet', '')

        tweet = get_latest_tweet(username)
        if not tweet:
            continue

        # порівнюємо по даті (можна замінити на id, якщо будеш зберігати)
        if tweet['date'] != last_id:
            message = (
                f"🔔 New from <b>@{username}</b>\n\n"
                f"{tweet['text']}\n\n"
                f"🔗 <a href='{tweet['url']}'>View</a>"
            )
            send_telegram(message)
            acc['last_tweet'] = tweet['date']
            changed = True

    if changed:
        with open(ACCOUNTS_FILE, 'w') as f:
            json.dump(accounts, f)

if __name__ == '__main__':
    main()

