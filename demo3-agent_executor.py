import os
from openai import OpenAI
from dotenv import load_dotenv

# 1. 初始化配置
load_dotenv()
client = OpenAI(
    api_key=os.getenv("api_key"),
    base_url=os.getenv("base_url")
)

# 2. 准备提示词文件 (如果没有 agent.md，我们先创建一个)
if not os.path.exists("agent.md"):
    with open("agent.md", "w", encoding="utf-8") as f:
        f.write("""你是一个高效的系统助手。
1. 如果你需要执行系统命令来完成任务，请必须严格按照格式回复：命令: <具体指令>
2. 如果你认为任务已完成，或者只是普通对话，请直接回复文字。
3. 当你收到命令执行结果后，请根据结果判断下一步动作。""")

# 3. 读取外部提示词文件
with open("agent.md", "r", encoding="utf-8") as f:
    system_prompt = f.read()

# 初始化对话历史，并加入系统提示词
messages = [{"role": "system", "content": system_prompt}]

print("--- Agent 已启动，您可以下达指令（如：帮我创建一个 test.txt） ---")

# 4. 主循环：处理用户输入
while True:
    try:
        user_input = input("\nUser: ")
        if not user_input.strip(): continue
        
        messages.append({"role": "user", "content": user_input})
        
        # 5. Agent 内部循环：处理多步指令执行
        while True:
            completion = client.chat.completions.create(
                model=os.getenv("model"),
                messages=messages
            )
            reply = completion.choices[0].message.content
            
            # 判断是否为命令格式 (例如 "命令: ls")
            if "命令:" in reply:
                # 提取命令部分（支持“命令:”出现在回复开头的情况）
                cmd = reply.split("命令:")[1].strip().split('\n')[0]
                print(f"🤖 Agent 申请执行命令: {cmd}")
                
                # 执行系统命令并获取结果
                # 注意：os.popen 在某些环境可能需要处理编码，这里简单处理
                with os.popen(cmd) as pipe:
                    result = pipe.read()
                
                print(f"📝 执行结果: {result if result else '(执行成功，无回显)'}")
                
                # 将 Agent 的思考过程和执行结果都存入 context
                messages.append({"role": "assistant", "content": reply})
                messages.append({"role": "user", "content": f"执行结果: {result}"})
                
                # 继续内部循环，让 AI 决定下一步做什么
            else:
                # 如果不是命令，说明是最终回复，跳出内部循环
                print(f"AI: {reply}")
                messages.append({"role": "assistant", "content": reply})
                break
                
    except KeyboardInterrupt:
        print("\nAgent 已停止。")
        break
    except Exception as e:
        print(f"运行出错: {e}")
        break