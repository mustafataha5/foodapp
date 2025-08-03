import os
import requests
import json
from bs4 import BeautifulSoup
import time

def create_folder(name):
    if not os.path.exists(name):
        os.makedirs(name)
        print(f"[+] Created folder: {name}")
    else:
        print(f"[!] Folder already exists: {name}")

def get_bing_image_urls(query, max_results=15):
    url = f"https://www.bing.com/images/search?q={query}&form=HDRSC2&first=1&tsc=ImageBasicHover"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/114.0.0.0 Safari/537.36"
        )
    }

    print(f"[>] Searching Bing Images for: '{query}' (up to {max_results} results)")

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"[X] Request failed: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    image_urls = []

    for a_tag in soup.find_all('a', class_='iusc'):
        try:
            m_json = json.loads(a_tag.get('m'))
            murl = m_json.get('murl')
            if murl and murl not in image_urls:
                image_urls.append(murl)
            if len(image_urls) >= max_results:
                break
        except Exception:
            continue

    print(f"[i] Found {len(image_urls)} potential image URLs.")
    return image_urls

def download_images(urls, folder_name):
    j = 1
    for i, url in enumerate(urls):
        ext = url.split('.')[-1].split('?')[0].split('#')[0]
        if not ext or len(ext) > 5 or '/' in ext:
            ext = 'jpg'

        filename = os.path.join(folder_name, f"{j}.{ext}")
        try:
            res = requests.get(url, timeout=10)
            if res.status_code == 200:
                with open(filename, 'wb') as f:
                    f.write(res.content)
                print(f"[✓] Downloaded: {filename}")
                j += 1
                time.sleep(0.3)
            else:
                print(f"[!] Failed to download (status {res.status_code}): {url}")
        except Exception as e:
            print(f"[X] Error downloading {url}: {e}")

def main():
    query = input("Enter ingredient name: ").strip().lower().replace(" ", "_")
    if not query:
        print("No input provided. Exiting.")
        return

    create_folder(query)
    image_urls = get_bing_image_urls(query)
    if not image_urls:
        print("[X] No image URLs found for the given query.")
        return

    download_images(image_urls, query)

if __name__ == "__main__":
    main()