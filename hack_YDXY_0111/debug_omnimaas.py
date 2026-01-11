import requests
import json

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"

import requests
import json

API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
BASE_URL = "https://api.omnimaas.com/v1"

def debug_models():
    print(f"Listing models from: {BASE_URL}/models")
    try:
        response = requests.get(
            f"{BASE_URL}/models",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            models = response.json().get('data', [])
            print(f"Found {len(models)} models.")
            
            # Save to file for inspection
            with open("available_models.txt", "w", encoding="utf-8") as f:
                for m in models:
                    f.write(f"ID: {m['id']}, Owner: {m.get('owned_by')}, Root: {m.get('root')}\n")
            print("Saved model list to available_models.txt")
            
            # Check for the specific UUID
            target_uuid = "d81c2eeca02b483d81e7dceddefb2395"
            found = False
            for m in models:
                if target_uuid in str(m):
                    print(f"!!! FOUND TARGET UUID in model: {m}")
                    found = True
            
            if not found:
                print(f"Target UUID {target_uuid} not found in model list.")
                
        else:
            print(f"Error listing models: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    debug_models()
