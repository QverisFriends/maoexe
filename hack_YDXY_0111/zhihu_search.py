import requests
import json
import urllib.parse
from ddgs import DDGS
from bs4 import BeautifulSoup
import time

# Configuration
# Using OmniMaaS for summarization
API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
API_URL = "https://api.omnimaas.com/v1/chat/completions"
# Using the working model found in tests
MODEL = "gemini-3-pro-image-preview" # Or better text model if available, e.g. deepseek-v3.2

def search_zhihu_ddg(query, max_results=3):
    """
    Use DuckDuckGo to search specifically on zhihu.com
    """
    print(f"Searching DuckDuckGo for: site:zhihu.com {query}")
    results = []
    try:
        with DDGS() as ddgs:
            # Adding site:zhihu.com to query
            ddg_query = f"site:zhihu.com {query}"
            ddg_results = ddgs.text(ddg_query, max_results=max_results)
            
            for r in ddg_results:
                results.append({
                    "title": r['title'],
                    "url": r['href'],
                    "snippet": r['body']
                })
    except Exception as e:
        print(f"DDG Search Error: {e}")
        
    return results

def scrape_article_content(url):
    """
    Simple scraper to get main text from Zhihu article/answer
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Try to find main content
            # Zhihu uses different classes. 
            # Question Answer: .RichContent-inner
            # Article: .Post-RichText
            
            content = ""
            rich_content = soup.find('div', class_='RichContent-inner')
            if rich_content:
                content = rich_content.get_text(strip=True)
            else:
                post_content = soup.find('div', class_='Post-RichText')
                if post_content:
                    content = post_content.get_text(strip=True)
                else:
                    # Fallback to body text
                    content = soup.get_text(strip=True)
            
            return content[:2000] # Limit length
    except Exception as e:
        print(f"Scrape Error for {url}: {e}")
    return ""

def summarize_with_llm(query, articles):
    """
    Summarize the articles using LLM
    """
    if not articles:
        return "未找到相关文章。"
        
    context = ""
    for i, art in enumerate(articles):
        context += f"文章 {i+1}:\n标题: {art['title']}\n链接: {art['url']}\n摘要: {art['snippet']}\n内容片段: {art.get('content', '')[:500]}\n\n"
        
    prompt = (
        f"用户查询: {query}\n\n"
        f"以下是知乎上的相关讨论和文章:\n{context}\n"
        f"请根据以上信息，为用户总结关于'{query}'的知乎观点和关键信息。"
        f"请用条理清晰的列表形式输出，并附上参考链接。"
    )
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "你是一个智能助手，擅长总结知乎上的知识和观点。"},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            return f"LLM Error: {response.text}"
    except Exception as e:
        return f"LLM Exception: {e}"

def main():
    import sys
    query = "人工智能"
    if len(sys.argv) > 1:
        query = sys.argv[1]
        
    print(f"--- Zhihu Search & Summarize: {query} ---")
    
    # 1. Search
    articles = search_zhihu_ddg(query)
    print(f"Found {len(articles)} articles.")
    
    # 2. Scrape (Optional, but better for summary)
    for art in articles:
        print(f"Scraping: {art['title']}")
        content = scrape_article_content(art['url'])
        art['content'] = content
        time.sleep(1) # Be nice
        
    # 3. Summarize
    print("\nGenerating Summary...")
    summary = summarize_with_llm(query, articles)
    print("\n" + "="*50)
    print(summary)
    print("="*50)

if __name__ == "__main__":
    main()
