import os
import requests
import json
from flask import Flask, render_template, request, jsonify
from bs4 import BeautifulSoup
import qveris_client
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

# Configuration
# Switching to OmniMaaS as api.deepseek.com is unreachable
API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
API_URL = "https://api.omnimaas.com/v1/chat/completions"
TEXT_MODEL = "gemini-3-pro-image-preview" # Using the verified model name

def get_mao_quotes_json(user_question):
    """
    根据用户问题，调用 API 获取三句最合适的毛泽东语录，返回 JSON 格式
    """
    if not API_KEY:
        return {"error": "未找到 API Key。"}

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    # Updated system prompt to request JSON output with neutral tone
    system_prompt = (
        "你是一个精通东方历史智慧与战略哲学的助手。"
        "用户的输入是一个问题或一种情境。"
        "你的任务是检索并引用【三句】最恰当的历史名言（主要出自《毛泽东选集》或相关语录）来回应用户。"
        "请务必只返回一个标准的 JSON 数组，不要包含任何 Markdown 格式。"
        "在解析（explanation）中，侧重于战略、哲学和人生智慧的解读，尽量避免使用过于政治化的口号或称谓（如'毛主席教导我们'），而是从普世智慧的角度分析。"
        "数组中的每个元素包含以下字段："
        "1. quote: 语录内容"
        "2. source: 出处（如《矛盾论》、《实践论》等，只写篇名即可）"
        "3. explanation: 智慧解析"
    )
    
    data = {
        "model": TEXT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question}
        ],
        "temperature": 0.7,
        "stream": False
        # response_format removed as it varies by provider/model
    }

    try:
        response = requests.post(API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Clean up potential markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        return json.loads(content)
    except requests.exceptions.RequestException as e:
        return {"error": f"请求 API 失败: {e}"}
    except json.JSONDecodeError:
        return {"error": "解析响应失败，API 未返回有效的 JSON。", "raw_content": content}
    except Exception as e:
        return {"error": f"发生未知错误: {e}"}

def summarize_zhihu_content(query, items):
    """
    Summarize Zhihu search results using LLM.
    """
    if not items:
        return "未找到相关的知乎内容。"
        
    # Prepare content for LLM
    context_text = ""
    for i, item in enumerate(items[:5]): # Limit to top 5 for context window
        # Strip HTML from content
        clean_content = item.get('content', '')
        try:
            soup = BeautifulSoup(clean_content, 'html.parser')
            clean_content = soup.get_text()[:500] # Limit length per item
        except:
            pass
        context_text += f"[{i+1}] 标题：{item.get('title')}\n内容摘要：{clean_content}\n链接：{item.get('url')}\n\n"
        
    system_prompt = (
        "你是一个善于总结和归纳的助手。"
        "用户的输入是一个问题和相关的知乎搜索结果。"
        "请根据搜索结果，为用户总结关于该问题的知乎主流观点。"
        "要求："
        "1. 总结内容严格控制在100字以内。"
        "2. 直接输出总结内容，不要包含任何引用标记（如[1]）或来源列表。"
        "保持客观、理性的语气。"
    )
    
    data = {
        "model": TEXT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"问题：{query}\n\n搜索结果：\n{context_text}"}
        ],
        "temperature": 0.5,
        "stream": False
    }
    
    try:
        response = requests.post(API_URL, headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}, json=data)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        return f"总结知乎内容失败: {e}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ask', methods=['POST'])
def ask():
    data = request.json
    question = data.get('question')
    if not question:
        return jsonify({"error": "请输入问题"}), 400
    
    # Use ThreadPoolExecutor to run tasks in parallel
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit tasks
        future_quotes = executor.submit(get_mao_quotes_json, question)
        future_zhihu = executor.submit(get_zhihu_data, question)
        
        # Wait for results
        quotes_res = future_quotes.result()
        zhihu_result = future_zhihu.result()

    # Process Mao Quotes
    mao_quotes = []
    if isinstance(quotes_res, dict) and "quotes" in quotes_res:
         mao_quotes = quotes_res["quotes"]
    elif isinstance(quotes_res, list):
        mao_quotes = quotes_res
    elif isinstance(quotes_res, dict) and "error" in quotes_res:
        mao_quotes = [{"quote": "API Error", "source": "System", "explanation": quotes_res["error"]}]
    else:
        mao_quotes = quotes_res if isinstance(quotes_res, list) else []

    # Process Zhihu Data
    zhihu_summary = zhihu_result.get("summary", "")
    zhihu_items = zhihu_result.get("items", [])
    if "error" in zhihu_result:
         zhihu_summary = f"知乎搜索失败: {zhihu_result['error']}"
        
    # Return combined result
    return jsonify({
        "mao_quotes": mao_quotes,
        "zhihu_summary": zhihu_summary,
        "zhihu_items": zhihu_items
    })

def get_zhihu_data(question):
    """Helper function to get Zhihu content and summary"""
    try:
        zhihu_res = qveris_client.get_zhihu_content(question)
        if "error" in zhihu_res:
            return {"error": zhihu_res['error']}
        
        items = zhihu_res.get("items", [])
        summary = summarize_zhihu_content(question, items)
        return {"items": items, "summary": summary}
    except Exception as e:
        return {"error": str(e)}

# OmniMaaS / Banana API Configuration
BANANO_API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
BANANO_API_URL = "https://api.omnimaas.com/v1/chat/completions"
# Using the working model found in tests
BANANO_MODEL = "gemini-3-pro-image-preview" 

@app.route('/api/generate_image', methods=['POST'])
def generate_image():
    import re
    import random

    data = request.json
    quote = data.get('quote')
    if not quote:
        return jsonify({"error": "Missing quote content"}), 400

    # 1. Cyberpunk Tarot Prompt Construction
    base_prompt = (
        f"A futuristic cyberpunk tarot card design representing the concept: '{quote}'. "
        "Style: Pixel art mixed with high-fidelity neon aesthetics. "
        "Colors: Deep purple, neon green, cyan, electric blue. "
        "Elements: Glitch effects, circuitry patterns, holographic text overlay. "
        "Composition: Central symbolic figure or object, framed by technical data interfaces. "
        "Mood: Philosophical, rebellious, high-tech."
    )

    notice = None
    image_url = None

    # 2. Attempt with OmniMaaS (Banana) API
    try:
        payload = {
            "model": BANANO_MODEL,
            "messages": [
                {"role": "system", "content": "You are an AI art generator. Generate an image based on the prompt. Return ONLY the image URL."},
                {"role": "user", "content": base_prompt}
            ],
            "max_tokens": 1000
        }
        
        headers = {
            "Authorization": f"Bearer {BANANO_API_KEY}",
            "Content-Type": "application/json"
        }

        print(f"Requesting OmniMaaS Image: {BANANO_API_URL} with model {BANANO_MODEL}")
        response = requests.post(BANANO_API_URL, headers=headers, json=payload, timeout=60) # Increased timeout for image gen
        
        if response.status_code == 200:
            res_json = response.json()
            content = res_json['choices'][0]['message']['content'].strip()
            
            # Check for Markdown image syntax ![image](url)
            markdown_match = re.search(r'!\[.*?\]\((.*?)\)', content)
            
            # Check for plain URL or Data URI
            url_match = re.search(r'https?://[^\s<>")]+|data:image/[^\s<>")]+', content)
            
            if markdown_match:
                image_url = markdown_match.group(1)
                notice = "Generated via OmniMaaS (Gemini)"
            elif url_match:
                image_url = url_match.group(0)
                notice = "Generated via OmniMaaS (Gemini)"
            else:
                print(f"OmniMaaS Response (No URL found): {content[:200]}...")
        else:
            print(f"OmniMaaS Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"OmniMaaS Exception: {e}")

    # 3. Fallback to Pollinations.ai (Flux)
    if not image_url:
        notice = "Fallback: Pollinations.ai (OmniMaaS Unreachable)"
        # Use a random seed to ensure variety
        seed = random.randint(0, 999999)
        # Encode prompt
        encoded_prompt = requests.utils.quote(base_prompt)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=1024&model=flux&seed={seed}"

    return jsonify({
        "image_url": image_url,
        "notice": notice
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
