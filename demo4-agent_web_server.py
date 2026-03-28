import os
import subprocess
from flask import Flask, request, jsonify, render_template
from openai import OpenAI
from dotenv import load_dotenv

# 1. 配置加载
load_dotenv()
client = OpenAI(
    api_key=os.getenv("api_key"),
    base_url=os.getenv("base_url")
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
            model=os.getenv("model"),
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