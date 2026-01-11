import requests
import json

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
MODEL_NAME = "gemini-3-pro-image-preview"

def test_endpoints():
    print(f"Testing model: {MODEL_NAME}")
    
    # 1. Chat Completions
    url1 = "https://api.omnimaas.com/v1/chat/completions"
    print(f"\n--- Endpoint 1: {url1} ---")
    try:
        payload = {
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": "Generate a cyberpunk tarot card image."}],
            "max_tokens": 1000
        }
        response = requests.post(
            url1,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

    # 2. Image Generations
    url2 = "https://api.omnimaas.com/v1/images/generations"
    print(f"\n--- Endpoint 2: {url2} ---")
    try:
        payload = {
            "model": MODEL_NAME,
            "prompt": "A cyberpunk tarot card",
            "n": 1,
            "size": "1024x1024"
        }
        response = requests.post(
            url2,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

    # 3. Image Edits (Skipping strictly because it requires file upload, but checking existence)
    # Actually, let's try a dummy request to see if the endpoint is even reachable/valid for this model
    url3 = "https://api.omnimaas.com/v1/images/edits"
    print(f"\n--- Endpoint 3: {url3} (Check Only) ---")
    print("Skipping full test as it requires file upload. If others fail, we can revisit.")

    # 4. Gemini GenerateContent
    url4 = f"https://api.omnimaas.com/v1beta/{MODEL_NAME}:generateContent"
    print(f"\n--- Endpoint 4: {url4} ---")
    try:
        # Gemini payload structure
        payload = {
            "contents": [{
                "parts": [{"text": "Generate a cyberpunk tarot card image."}]
            }]
        }
        # Sometimes these proxies use key in header, sometimes in query param 'key'
        # Trying header first
        response = requests.post(
            url4,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_endpoints()
