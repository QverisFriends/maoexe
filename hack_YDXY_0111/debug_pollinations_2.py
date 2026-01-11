import requests

urls = [
    "https://pollinations.ai/p/cat.jpg",
    "https://pollinations.ai/p/cat?model=flux",
    "https://pollinations.ai/prompt/cat",
    "https://image.pollinations.ai/prompt/cat?nologo=true&model=flux", # Try explicitly requesting flux on old endpoint
    "https://image.pollinations.ai/prompt/cat?width=1024&height=1024&seed=42&nologo=true"
]

for url in urls:
    print(f"Testing: {url}")
    try:
        r = requests.get(url, timeout=10, allow_redirects=True)
        print(f"Status: {r.status_code}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        print(f"Start: {r.content[:20]}")
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 10)
