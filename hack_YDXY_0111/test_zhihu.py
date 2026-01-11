import requests
import json
import urllib.parse
from bs4 import BeautifulSoup
import re

def test_zhihu_scrape(query):
    url = f"https://www.zhihu.com/search?type=content&q={urllib.parse.quote(query)}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
    }
    
    try:
        print(f"Scraping Zhihu for: {query}")
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Look for the initial state script
            script = soup.find('script', id='js-initialData')
            if script:
                data = json.loads(script.string)
                # Navigate the JSON to find search results
                # Usually under initialState -> search -> generalSearch -> data
                # But structure changes. Let's print keys.
                # print(data.keys())
                
                if 'initialState' in data:
                    search_data = data['initialState'].get('search', {}).get('generalSearch', {}).get('data', [])
                    # If not found, try other paths or print keys
                    
                    results = []
                    for item in search_data: # search_data might be a dict or list
                         # In some versions it's a dict with keys as IDs? No, usually list.
                         # Wait, generalSearch might store data in a different way.
                         pass
                    
                    # Let's try to extract from the raw text using regex if JSON path is hard
                    # Or just dump part of the JSON to inspect
                    # print(json.dumps(data['initialState'].get('search', {}), indent=2, ensure_ascii=False)[:1000])
                    
                    # Actually, let's just use regex on the script content to find titles/excerpts
                    # This is fragile but might work for a hackathon
                    pass
                
                return data # Return the whole data to inspect in main
            else:
                print("No js-initialData script found")
        else:
            print(f"Error: {response.status_code}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    data = test_zhihu_scrape("人工智能")
    if data:
        try:
            search_res = data['initialState']['search']['generalSearch']['data']
            # It seems 'data' is a dict in some versions? Or list.
            # Let's print the type
            print(f"Search Data Type: {type(search_res)}")
            
            count = 0
            for key, val in search_res.items() if isinstance(search_res, dict) else enumerate(search_res):
                item = val if isinstance(search_res, dict) else key # Wait, enumerate gives (index, item)
                item = val if isinstance(search_res, dict) else val
                
                if isinstance(item, dict) and 'object' in item:
                    obj = item['object']
                    title = obj.get('title', 'No Title')
                    # Replace <em>
                    title = title.replace("<em>", "").replace("</em>", "")
                    content = obj.get('content', '') or obj.get('excerpt', '')
                    content = content.replace("<em>", "").replace("</em>", "")
                    url = obj.get('url', '')
                    if 'question' in obj:
                         url = f"https://www.zhihu.com/question/{obj['question']['id']}"
                    
                    print(f"Title: {title}")
                    print(f"URL: {url}")
                    print(f"Content: {content[:50]}...")
                    print("-" * 20)
                    count += 1
                    if count >= 3: break
        except Exception as e:
            print(f"Parsing Error: {e}")
