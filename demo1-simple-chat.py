from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


client = OpenAI(api_key=os.getenv("api_key"), base_url=os.getenv("base_url"))

def chat():
    # 1. 获取用户输入
    user_input = input("User: ")
    
    # 2. 调用大模型
    completion = client.chat.completions.create(
        model=os.getenv("model"),
        messages=[{"role": "user", "content": user_input}]
    )
    
    # 3. 打印回复
    print(f"AI: {completion.choices[0].message.content}")

# 运行
chat()