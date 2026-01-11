import requests
import json
import urllib.parse

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"

# 1. Testing Pollinations IMAGE Endpoint
print("--- Testing Pollinations IMAGE Endpoint ---")
base_url = "https://gen.pollinations.ai/v1/images/generations" # Standard OpenAI Image Endpoint
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "nano-banana-pro", # Try this model name
    "prompt": "neon cyber cat",
    "n": 1,
    "size": "1024x1024"
}

try:
    print(f"Testing URL: {base_url}")
    resp = requests.post(base_url, headers=headers, json=payload, timeout=20)
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.text[:500]}")
except Exception as e:
    print(f"Error: {e}")

print("-" * 20)

# 2. Testing Pollinations GET URL with Accept Header
print("--- Testing Pollinations GET URL with Header ---")
prompt = "cyberpunk cat"
encoded_prompt = urllib.parse.quote(prompt)
url = f"https://pollinations.ai/p/{encoded_prompt}"

try:
    print(f"Testing URL: {url}")
    # Add fake user agent and accept header
    h = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "image/jpeg, image/png, image/*"
    }
    r = requests.get(url, headers=h, timeout=10, allow_redirects=True)
    print(f"Status: {r.status_code}")
    print(f"Content-Type: {r.headers.get('Content-Type')}")
    print(f"Content Length: {len(r.content)}")
    # Check first few bytes to see if it's image
    print(f"Start of content: {r.content[:20]}")
except Exception as e:
    print(f"Error: {e}")
