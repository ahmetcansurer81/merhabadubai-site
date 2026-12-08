"""Yayından sonra sitemap'teki URL'leri IndexNow'a (Bing, Yandex, Seznam...) bildirir.
Kullanım: python3 indexnow.py  (push'tan ~1 dk sonra çalıştır)"""
import json, re, urllib.request

KEY = "85c66880e735b2ec9e996681a9859f3f"
HOST = "merhabadubai.com"
urls = re.findall(r"<loc>([^<]+)</loc>", open("sitemap.xml", encoding="utf-8").read())
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
print("IndexNow:", urllib.request.urlopen(req, timeout=20).status, len(urls), "URL")
