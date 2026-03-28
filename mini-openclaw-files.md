# mini-openclaw Python 文件汇总

## demo1-simple-chat.py - 简单聊天

```python
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


client = OpenAI(api_key=os.getenv("api_key"), base_url="https://api.minimaxi.com/v1")

def chat():
    # 1. 获取用户输入
    user_input = input("User: ")
    
    # 2. 调用大模型
    completion = client.chat.completions.create(
        model="MiniMax-M2.7",
        messages=[{"role": "user", "content": user_input}]
    )
    
    # 3. 打印回复
    print(f"AI: {completion.choices[0].message.content}")

# 运行
chat()
```

---

## demo2-context-loop.py - 持续对话

```python
import os
from openai import OpenAI
from dotenv import load_dotenv

# 1. 加载环境变量（确保你的 .env 文件中有 api_key）
load_dotenv()

# 2. 初始化客户端
# 注意：这里沿用了你代码中的 MiniMax 配置，如果需要用 Claude，请更换对应的 base_url 和 model 名称
client = OpenAI(
    api_key=os.getenv("api_key"), 
    base_url="https://api.minimaxi.com/v1"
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
                model="MiniMax-M2.7", 
                messages=messages
            )
            
            # 6. 获取并打印回复
            reply = completion.choices[0].message.content
            print(f"AI: {reply}")
            
            # 7. 重要：将 AI 的回复也存入历史，实现"记忆"功能
            messages.append({"role": "assistant", "content": reply})
            
        except KeyboardInterrupt:
            print("\n对话已结束。")
            break
        except Exception as e:
            print(f"发生错误: {e}")
            break

if __name__ == "__main__":
    continuous_chat()
```

---

## demo3-agent_executor.py - Agent 执行器

```python
import os
from openai import OpenAI
from dotenv import load_dotenv

# 1. 初始化配置
load_dotenv()
client = OpenAI(
    api_key=os.getenv("api_key"), 
    base_url="https://api.minimaxi.com/v1" # 沿用你的 Minimax 链接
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
                model="MiniMax-M2.7", # 确保模型支持你的指令理解
                messages=messages
            )
            reply = completion.choices[0].message.content
            
            # 判断是否为命令格式 (例如 "命令: ls")
            if "命令:" in reply:
                # 提取命令部分（支持"命令:"出现在回复开头的情况）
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
```

---

## demo4-agent_web_server.py - Web 服务器

```python
import os
import subprocess
from flask import Flask, request, jsonify, render_template
from openai import OpenAI
from dotenv import load_dotenv

# 1. 配置加载
load_dotenv()
client = OpenAI(
    api_key=os.getenv("api_key"), 
    base_url="https://api.minimaxi.com/v1"
)

app = Flask(__name__)

# 2. 准备 System Prompt
AGENT_PROMPT = """你是一个自动控制助手。
规则：
1. 必须通过回复 '命令: <shell指令>' 来操作文件或系统。
2. 每次只给出一个命令，不要带反引号或 Markdown 代码块。
3. 如果任务完成，请直接回复最终结果。
4. 收到执行结果后，根据结果继续下一步，直到完成任务。"""

# 用于存储对话历史（生产环境建议按用户 Session 存储）
chat_history = [{"role": "system", "content": AGENT_PROMPT}]

@app.route('/')
def index():
    # 访问根目录时，返回刚刚创建的 html 页面
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def handle_chat():
    global chat_history
    data = request.json
    user_msg = data.get("message")
    
    if not user_msg:
        return jsonify({"status": "error", "message": "No message provided"}), 400

    # 将用户输入加入历史
    chat_history.append({"role": "user", "content": user_msg})
    
    # --- Agent 内部思考/执行循环 ---
    max_steps = 10  # 防止死循环
    current_step = 0
    
    while current_step < max_steps:
        completion = client.chat.completions.create(
            model="MiniMax-M2.7",
            messages=chat_history
        )
        
        reply = completion.choices[0].message.content
        print(f"AI Step {current_step}: {reply}") # 后台打印思考过程

        # 检查是否包含命令
        if "命令:" in reply:
            # 提取并清理命令
            cmd = reply.split("命令:")[1].strip().replace("`", "").split('\n')[0]
            
            try:
                # 执行命令并捕获输出
                result = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True)
                if not result: result = "(执行成功，无回显)"
            except subprocess.CalledProcessError as e:
                result = f"错误: {e.output}"
            except Exception as e:
                result = f"异常: {str(e)}"
            
            # 把 AI 的回复和结果喂回去，继续循环
            chat_history.append({"role": "assistant", "content": reply})
            chat_history.append({"role": "user", "content": f"执行结果: {result}"})
            current_step += 1
        else:
            # 没有命令了，说明任务完成，返回给前端
            chat_history.append({"role": "assistant", "content": reply})
            return jsonify({
                "status": "success", 
                "reply": reply,
                "history_length": len(chat_history)
            })

    return jsonify({"status": "timeout", "reply": "任务步骤过多，已强制停止。"})

# 3. 启动服务
if __name__ == '__main__':
    # host='0.0.0.0' 允许局域网内的设备（如手机）访问
    print("Agent Web Server 启动在 http://localhost:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
```

---

## 文件说明

| 文件 | 功能 |
|------|------|
| demo1-simple-chat.py | 基础单轮对话 |
| demo2-context-loop.py | 多轮持续对话（带记忆） |
| demo3-agent_executor.py | 可执行系统命令的 Agent |
| demo4-agent_web_server.py | Web 版 Agent 服务 |