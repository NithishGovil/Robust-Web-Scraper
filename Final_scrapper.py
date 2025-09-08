# scraper.py (Final version, replacing previous code)

import requests
import random
import time
from bs4 import BeautifulSoup
from backoff import on_exception, expo
# from captcha_solver import solve_captcha, handle_captcha_resubmission # Uncomment for real use

# --- ProxyManager Class (from Step 2) ---
class ProxyManager:
    def __init__(self):
        # In a real application, you would source and validate proxies here [cite: 9]
        self._proxies = [
            # Add your free or paid proxy servers here [cite: 9]
            # Format: "http://user:pass@host:port" or "http://host:port" [cite: 66]
        ]
        self._unhealthy_proxies = set()

    def get_proxy(self):
        """Returns a random, healthy proxy from the pool."""
        available_proxies = [p for p in self._proxies if p not in self._unhealthy_proxies]
        if not available_proxies:
            raise Exception("No healthy proxies available.")
        
        proxy = random.choice(available_proxies) [cite: 75]
        return {"http": proxy, "https": proxy} [cite: 81]

    def blacklist_proxy(self, proxy_url):
        """Adds a failing proxy to the blacklist.""" [cite: 29]
        print(f"Blacklisting proxy: {proxy_url}")
        self._unhealthy_proxies.add(proxy_url.get("http"))

# --- User-Agent List (from Step 3) ---
USER_AGENTS = [
      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.5060.53 Safari/537.36"
]

# Initialize the proxy manager
proxy_manager = ProxyManager()

# Use a decorator for exponential backoff on request failures [cite: 28, 73]
@on_exception(expo, requests.exceptions.RequestException, max_tries=5)
def scrape_with_retry(url):
    """
    Sends a request through a rotating proxy with rotating headers. 
    Implements retry logic with exponential backoff.
    """
    proxy = proxy_manager.get_proxy()
    headers = {"User-Agent": random.choice(USER_AGENTS)} [cite: 76]

    try:
        # Randomize request intervals to mimic human behavior [cite: 32]
        time.sleep(random.uniform(1, 4)) 

        print(f"Attempting to scrape {url} using proxy {proxy.get('http')}")
        response = requests.get(
            url,
            proxies=proxy,
            headers=headers,
            timeout=15 [cite: 83]
        )
        
        # Handle specific HTTP errors that indicate blocking [cite: 30]
        if response.status_code in [403, 429, 503]:
            print(f"Recieved status code {response.status_code}. Blacklisting proxy.")
            proxy_manager.blacklist_proxy(proxy)
            # Raise an error to trigger the backoff mechanism
            response.raise_for_status()

        response.raise_for_status() [cite: 90]
        
        # --- CAPTCHA Detection Placeholder ---
        # In a real system, you would detect CAPTCHAs in the HTML response [cite: 19]
        if "captcha" in response.text.lower():
            print("CAPTCHA detected!")
            # This is where you would call your CAPTCHA solving service [cite: 21]
            return None # For now, we just stop

        return response.text

    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}. Proxy {proxy.get('http')} will be blacklisted.")
        proxy_manager.blacklist_proxy(proxy)
        raise e # Reraise exception to allow backoff to trigger

# Update the main execution block
if __name__ == "__main__":
    target_url = "http://quotes.toscrape.com"
    # Note: To test the proxy logic, you need to populate the ProxyManager list.
    # Without proxies, this will fail.
    # To run without proxies, revert to calling the old `fetch_page` function.
    html_content = scrape_with_retry(target_url) 
    if html_content:
        data = parse_data(html_content)
        print("Successfully extracted data:")
        print(data)

class ScrapingEngine:
    """A robust scraping engine with proxy management and resilience.""" [cite: 117]
    def __init__(self):
        self.proxy_manager = ProxyManager()

    @on_exception(expo, requests.exceptions.RequestException, max_tries=5)
    def fetch(self, url):
        proxy = self.proxy_manager.get_proxy()
        headers = {"User-Agent": random.choice(USER_AGENTS)}

        try:
            time.sleep(random.uniform(1, 4)) # Request timing randomization [cite: 124]
            print(f"Attempting to scrape {url} using proxy {proxy.get('http')}")
            
            response = requests.get(url, proxies=proxy, headers=headers, timeout=15)
            
            if response.status_code in [403, 429, 503]:
                print(f"Status {response.status_code}: Blacklisting proxy and retrying.")
                self.proxy_manager.blacklist_proxy(proxy)
                response.raise_for_status()

            response.raise_for_status()
            
            if "captcha" in response.text.lower():
                print("CAPTCHA detected! Initiating solving workflow.")
                # token = solve_captcha(response.content)
                # return handle_captcha_resubmission(url, token, proxy)
                return None # Placeholder

            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}. Blacklisting proxy.")
            self.proxy_manager.blacklist_proxy(proxy)
            raise e

    def parse(self, html):
        if not html: return []
        soup = BeautifulSoup(html, "lxml")
        quotes_data = []
        quotes = soup.find_all('div', class_='quote')
        for quote in quotes:
            text = quote.find('span', class_='text').get_text(strip=True)
            author = quote.find('small', class_='author').get_text(strip=True)
            quotes_data.append({"text": text, "author": author})
        return quotes_data
    
    def run(self, start_url):
        html = self.fetch(start_url)
        data = self.parse(html)
        return data

# --- Main Execution ---
if __name__ == "__main__":
    engine = ScrapingEngine()
    # IMPORTANT: You must add proxy IPs to the _proxies list in ProxyManager
    # for this code to run successfully.
    extracted_data = engine.run("http://quotes.toscrape.com")
    
    if extracted_data:
        print("\n--- EXTRACTION COMPLETE ---")
        # In a real system, you'd save this to JSON/CSV [cite: 26]
        for item in extracted_data:
            print(item)
    else:
        print("\n--- EXTRACTION FAILED ---")