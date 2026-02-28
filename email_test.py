import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlencode, urljoin, unquote, urlparse
import time

def search_urls(query, num_results=10):
    """Return a list of result URLs from a search engine."""
    # DuckDuckGo HTML version is usually easier to scrape without JS
    url = "https://html.duckduckgo.com/html/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    }
    data = {'q': query}
    
    try:
        print(f"Searching for: {query}...")
        resp = requests.post(url, headers=headers, data=data, timeout=15)
        
        if resp.status_code == 202:
            print("Search engine returned '202' (Challenged). It's likely blocking automated requests.")
            return []
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        links = []
        for a in soup.select('.result__url'):
            href = a.get('href')
            if href:
                if href.startswith('//'):
                    href = 'https:' + href
                    
                # Extract real URL if it's a DDG redirect
                if 'duckduckgo.com/l/?uddg=' in href:
                    href = unquote(href.split('uddg=')[1].split('&')[0])
                
                links.append(href)
                if len(links) >= num_results:
                    break
        return links
    except Exception as e:
        print(f"Search failed: {e}")
        return []

def extract_emails_from_text(text):
    """Return a set of emails found in the given text."""
    pattern = r'[a-zA-Z0-9.\-_+]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    return set(re.findall(pattern, text))

def scrape_emails_from_url(url):
    """Fetch a URL and return emails found in its HTML."""
    try:
        print(f"→ Scraping {url}")
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        # Disable SSL verification for testing purposes
        requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)
        resp = requests.get(url, timeout=10, headers=headers, verify=False)
        emails = extract_emails_from_text(resp.text)
        if emails:
            print(f"   Found: {emails}")
        return emails
    except Exception as e:
        print(f"   Failed to scrape {url}: {e}")
        return set()

def is_domain(query):
    """Simple check if the query looks like a domain name."""
    return "." in query and " " not in query

if __name__ == '__main__':
    # Note: 'rgit.com' is a parked domain (for sale). 
    # The active Mumbai college domain is 'mctrgit.ac.in'
    query = 'mctrgit.ac.in'
    print(f"Targeting: {query}")
    
    all_emails = set()
    urls = []
    
    # If it's a domain, try visiting it and its contact pages directly
    if is_domain(query):
        base_url = query if query.startswith("http") else f"https://{query}"
        urls.append(base_url)
        # Add basic contact subpages
        for sub in ["/contact", "/about", "/contact-us"]:
            urls.append(urljoin(base_url, sub))
            
    # Also add search engine results
    search_results = search_urls(query)
    urls.extend(search_results)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_urls = [x for x in urls if not (x in seen or seen.add(x))]

    if not unique_urls:
        print("No URLs found to scrape.")
    else:
        for u in unique_urls:
            emails = scrape_emails_from_url(u)
            all_emails |= emails
            time.sleep(1) # Be gentle to servers

    print("\n" + "="*40)
    print("FINAL EXTRACTED EMAILS:")
    if all_emails:
        # Filter out junk/system emails like sentry if needed, but keeping for now
        for email in sorted(all_emails):
            print(f" [+] {email}")
    else:
        print(" [!] No emails found.")
    print("="*40)