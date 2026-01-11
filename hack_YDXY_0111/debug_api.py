import requests
import json
import urllib.parse

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"

# 1. Testing Kie.ai / Banano Models
print("--- Testing Kie.ai Models ---")
base_url = "https://api.kie.ai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# List of potential model names based on "Nano Banana" being Gemini
models = [
    "nano-banana-pro", 
    "nano-banana",
    "gemini-3-pro-image-preview", # Nano Banana Pro
    "gemini-2.5-flash-image",     # Nano Banana
    "gemini-2.5-flash-image-preview",
    "flux", 
    "flux-pro",
    "midjourney"
]

for model in models:
    print(f"Testing Model: {model}")
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": "Generate an image of a neon cyber cat"}
        ],
        "max_tokens": 100
    }
    try:
        resp = requests.post(base_url, headers=headers, json=payload, timeout=10)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 10)


# 2. Testing Pollinations Fallback URL
print("\n--- Testing Pollinations Fallback ---")
prompt = "cyberpunk cat"
encoded_prompt = urllib.parse.quote(prompt)
urls_to_test = [
    f"https://image.pollinations.ai/prompt/{encoded_prompt}?nologo=true",
    f"https://pollinations.ai/p/{encoded_prompt}",
    f"https://image.pollinations.ai/p/{encoded_prompt}"
]

for url in urls_to_test:
    print(f"Testing URL: {url}")
    try:
        # Just check headers first to see if it redirects or returns image
        r = requests.get(url, timeout=5, stream=True)
        print(f"Status: {r.status_code}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        # If content-type is image, it works. If text/html, it might be the "Moved" page.
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 10)
