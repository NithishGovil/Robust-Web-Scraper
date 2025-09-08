# scraper.py
import requests
from bs4 import BeautifulSoup

def fetch_page(url):
    """Fetches the content of a URL and returns a BeautifulSoup object."""
    try:
        response = requests.get(url, timeout=10)
        # Raise an exception for bad status codes (4xx or 5xx)
        response.raise_for_status() 
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return None

def parse_data(html):
    """Parses the HTML to extract structured data (quotes).""" [cite: 26]
    if not html:
        return []
    
    soup = BeautifulSoup(html, "lxml") [cite: 97]
    quotes_data = []
    
    quotes = soup.find_all('div', class_='quote')
    for quote in quotes:
        # Data extraction logic [cite: 98]
        text = quote.find('span', class_='text').get_text(strip=True)
        author = quote.find('small', class_='author').get_text(strip=True)
        quotes_data.append({"text": text, "author": author})
        
    return quotes_data

if __name__ == "__main__":
    target_url = "http://quotes.toscrape.com"
    html_content = fetch_page(target_url)
    data = parse_data(html_content)
    print(data)


# building the proxy manager 
import random

class ProxyManager:
    """Manages sourcing, validating, and rotating proxy servers."""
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

# We will integrate this class in the next step.
# scraper.py (add these imports and code)
import time
from backoff import on_exception, expo

# A list of common User-Agent strings to mimic different browsers [cite: 69]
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