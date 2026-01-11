import requests
import json
import os

QVERIS_BASE_URL = "https://qveris.ai/api/v1"
# Use the working key provided by user
QVERIS_API_KEY = "sk-hJN85BEsVPY3Ax0rjV-ynj21-7mhehmZB1-GbzLBCVQ"

def search_tools(query, limit=5):
    """Search for available tools on Qveris."""
    # Correct endpoint is /search, not /tools/search
    url = f"{QVERIS_BASE_URL}/search"
    headers = {
        "Authorization": f"Bearer {QVERIS_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "query": query,
        "limit": limit
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            return response.json().get('results', [])
        else:
            print(f"Qveris Search Error: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        print(f"Qveris Search Exception: {e}")
        return []

def execute_tool(tool_id, parameters):
    """Execute a specific tool on Qveris."""
    # Note: tool_id must be a query parameter
    url = f"{QVERIS_BASE_URL}/tools/execute?tool_id={tool_id}"
    headers = {
        "Authorization": f"Bearer {QVERIS_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Heuristic: Wrap parameters in 'parameters' object based on testing
    payload = {
        "parameters": parameters
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Qveris Execute Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Qveris Execute Exception: {e}")
        return None

def get_zhihu_content(query):
    """
    Orchestrates the process:
    1. Search for 'Zhihu Search' tool.
    2. Execute it with the query.
    3. Parse and return relevant data.
    """
    print(f"Searching Qveris tools for: Zhihu {query}")
    tools = search_tools("zhihu search")
    
    selected_tool = None
    for tool in tools:
        # Prefer the V1 search tool found earlier
        if "zhihu" in tool.get('name', '').lower() or "zhihu" in tool.get('tool_id', '').lower():
            selected_tool = tool
            break
    
    if not selected_tool:
        # Fallback if no specific zhihu tool found (unlikely given previous tests)
        if tools:
            selected_tool = tools[0]
        else:
            return {"error": "No Zhihu search tool found on Qveris."}
            
    print(f"Selected Tool: {selected_tool.get('name')} ({selected_tool.get('tool_id')})")
    
    # Execute
    # The Zhihu tool expects 'keyword' parameter
    params = {"keyword": query}
    exec_result = execute_tool(selected_tool['tool_id'], params)
    
    if not exec_result or not exec_result.get('success'):
        error_msg = exec_result.get('error_message') if exec_result else "Unknown error"
        return {"error": f"Tool execution failed: {error_msg}"}
        
    # Parse result
    # The result structure we found: result -> result -> truncated_content (string JSON)
    inner_result = exec_result.get('result', {})
    truncated_content = inner_result.get('truncated_content')
    full_url = inner_result.get('full_content_file_url')
    
    data_json = None
    
    # Try parsing truncated content first
    if truncated_content:
        try:
            data_json = json.loads(truncated_content)
        except json.JSONDecodeError:
            print("Warning: Truncated content is not valid JSON. Attempting to fetch full content...")
            
    # If parsing failed or no truncated content, try full URL
    if not data_json and full_url:
        try:
            print(f"Fetching full content from: {full_url}")
            full_res = requests.get(full_url, timeout=60)
            if full_res.status_code == 200:
                data_json = full_res.json()
            else:
                print(f"Failed to fetch full content: {full_res.status_code}")
        except Exception as e:
            print(f"Exception fetching full content: {e}")
            
    if not data_json:
        return {"error": "Failed to retrieve or parse Zhihu content."}
        
    try:
        # Structure: {"code": 0, "data": {"data": [items...]}}
        items = data_json.get('data', {}).get('data', [])
        
        parsed_items = []
        for item in items:
            # Extract relevant fields
            # Note: The item structure depends on Zhihu API response
            # Usually has 'object' (article/answer), 'highlight', etc.
            
            # Simple extraction heuristic
            content = ""
            title = ""
            url = ""
            
            # If it's a search result wrapper
            target = item.get('object', item) # Sometimes 'object' holds the actual entity
            
            if 'title' in target:
                title = target['title']
            elif 'question' in target:
                title = target['question'].get('title', '')
                
            if 'content' in target:
                content = target['content']
            elif 'excerpt' in target:
                content = target['excerpt']
            
            if 'url' in target:
                url = target['url']
            
            # Clean up content (remove html tags if simple)
            # For now just append
            if title or content:
                parsed_items.append({
                    "title": title,
                    "content": content,
                    "url": url
                })
                
        return {"items": parsed_items[:10]} # Return top 10
        
    except json.JSONDecodeError:
        return {"error": "Failed to parse Zhihu tool response."}

if __name__ == "__main__":
    # Test run
    res = get_zhihu_content("人工智能")
    print(json.dumps(res, indent=2, ensure_ascii=False))
