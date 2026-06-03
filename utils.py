import json
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

def parse_langchain_history(messages):
    print(f"=== Parsing {len(messages)} Messages ===\n")
    
    for idx, msg in enumerate(messages):
        # Identify the role
        if isinstance(msg, HumanMessage):
            role = "USER"
        elif isinstance(msg, AIMessage):
            role = "AI"
        elif isinstance(msg, ToolMessage):
            role = f"TOOL RESPONSE ({msg.name})"
        else:
            role = "UNKNOWN"
            
        print(f"[{idx}] Role: {role}")
        
        if msg.content:
            if isinstance(msg.content, list):
                for content_block in msg.content:
                    if content_block.get("type") == "text":
                        print(f"Content: {content_block['text']}")
            else:
                print(f"Content: {msg.content}")
                
        if isinstance(msg, AIMessage) and msg.tool_calls:
            print("Tool Calls Request:")
            for tool in msg.tool_calls:
                print(f"  - Tool Name: {tool['name']}")
                print(f"  - Arguments: {json.dumps(tool['args'], indent=2)}")
                
        print("-" * 50)
