import os
from openai import OpenAI
from dotenv import load_dotenv

# 1. 加载环境变量（确保你的 .env 文件中有 api_key）
load_dotenv()

# 2. 初始化客户端
# 注意：这里沿用了你代码中的 MiniMax 配置，如果需要用 Claude，请更换对应的 base_url 和 model 名称
client = OpenAI(
    api_key=os.getenv("api_key"),
    base_url=os.getenv("base_url")
)

def continuous_chat():
    # 3. 初始化对话历史列表
    messages = [] 
    
    print("--- 已进入持续对话模式（输入 Ctrl+C 退出） ---")

    # 4. 进入无限循环
    while True:
        try:
            # 获取用户输入
            user_input = input("User: ")
            
            # 如果输入为空则跳过
            if not user_input.strip():
                continue
                
            # 将用户消息加入历史
            messages.append({"role": "user", "content": user_input})
            
            # 5. 调用大模型（传入完整的对话历史）
            # 注意：模型名称需确保你的供应商支持，例如 "MiniMax-M2.7"
            completion = client.chat.completions.create(
                model=os.getenv("model"), 
                messages=messages
            )
            
            # 6. 获取并打印回复
            reply = completion.choices[0].message.content
            print(f"AI: {reply}")
            
            # 7. 重要：将 AI 的回复也存入历史，实现“记忆”功能
            messages.append({"role": "assistant", "content": reply})
            
        except KeyboardInterrupt:
            print("\n对话已结束。")
            break
        except Exception as e:
            print(f"发生错误: {e}")
            break

if __name__ == "__main__":
    continuous_chat()