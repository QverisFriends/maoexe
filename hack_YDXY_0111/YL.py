import os
import requests
import json
import sys

# Configuration
API_KEY = "sk-nt5CwA8C_INXs7iTKw8OZjtYO9bp3coKpvHRiMKQWBg"
API_URL = "https://api.omnimaas.com/v1/chat/completions"
MODEL = "deepseek-v3.2"

def get_mao_quotes(user_question):
    """
    根据用户问题，调用 API 获取三句最合适的毛泽东语录
    """
    if not API_KEY:
        return "错误: 未找到 API Key。"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    # System prompt ensuring the persona is focused on Mao Zedong's quotations
    system_prompt = (
        "你是一个精通《毛泽东语录》的智慧助手。"
        "用户的输入是一个问题或一种情境。"
        "你的任务是检索并引用【三句】最恰当的毛泽东语录（毛主席的话）来回应用户。"
        "对于每一句语录，请按以下格式输出："
        "1. 【语录】：准确的引用。"
        "2. 【出处】：该语录的来源文章或讲话。"
        "3. 【解析】：简要解释为什么这句话适合当前的问题。"
        "\n请确保输出三句不同的语录。"
    )
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question}
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        return f"请求 API 失败: {e}"
    except KeyError:
        return f"解析响应失败: {response.text}"
    except Exception as e:
        return f"发生未知错误: {e}"

def main():
    print("--- 毛泽东语录智慧助手 (Powered by DeepSeek) ---")
    print("输入你的问题，我将为你检索三句最合适的毛主席语录。")
    print("输入 'q' 或 'exit' 退出。")
    
    while True:
        try:
            user_input = input("\n请输入你的问题: ")
            if user_input.lower() in ['q', 'exit', 'quit']:
                print("再见！")
                break
            
            if not user_input.strip():
                continue
                
            print("正在思考并检索语录...")
            response = get_mao_quotes(user_input)
            print("-" * 50)
            print(response)
            print("-" * 50)
            
        except KeyboardInterrupt:
            print("\n程序已终止。")
            break
        except EOFError:
            print("\n输入结束。")
            break

if __name__ == "__main__":
    main()
