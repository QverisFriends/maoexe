import requests
import json

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
BASE_URL = "https://api.omnimaas.com/v1"

models_to_test = [
    "dall-e-3",
    "wan2.5-t2i-preview",
    "doubao-seedream-4-0-250828",
    "gpt-image-1",
    "gemini-2.5-flash-image-preview",
    "sora-2",
    "vidu2.0"
]

def test_models():
    print(f"Testing models on {BASE_URL}...")
    
    for model in models_to_test:
        print(f"\n--- Testing {model} ---")
        
        # Method 1: Chat Completion (often used for wrappers)
        print("Method 1: Chat Completion")
        try:
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": "Generate an image of a cat."}],
                    "max_tokens": 100
                },
                timeout=10
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print("SUCCESS (Chat)!")
                print(response.text[:200])
                return # Found one!
            else:
                print(f"Error: {response.text[:100]}")
        except Exception as e:
            print(f"Ex: {e}")

        # Method 2: Image Generation
        print("Method 2: Image Generation")
        try:
            response = requests.post(
                f"{BASE_URL}/images/generations",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "prompt": "A cat",
                    "n": 1,
                    "size": "1024x1024"
                },
                timeout=10
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print("SUCCESS (Image)!")
                print(response.text[:200])
                return # Found one!
            else:
                print(f"Error: {response.text[:100]}")
        except Exception as e:
            print(f"Ex: {e}")

if __name__ == "__main__":
    test_models()
