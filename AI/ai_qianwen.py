#NEW_FILE_CODE
"""
阿里通义千问对话脚本
使用方法：python qwen_chat.py
"""

import os
import sys
from dashscope import Generation

# 配置你的 API Key（也可以通过环境变量设置）
# 获取方式：https://bailian.console.aliyun.com/
API_KEY = "你的API_KEY"  # 替换成你的 Key

def setup_api_key():
    """设置 API Key"""
    if API_KEY == "":
        print("\n⚠️  请先在代码中设置你的 API Key！")
        print("获取地址：https://bailian.console.aliyun.com/")
        print("或者设置环境变量：export DASHSCOPE_API_KEY=your_key")
        sys.exit(1)

    # 优先使用代码中的 Key，如果没有则尝试环境变量
    os.environ["DASHSCOPE_API_KEY"] = API_KEY
    print("✅ API Key 设置成功！\n")

def chat_with_qwen():
    """主对话函数"""
    print("=" * 50)
    print("🤖 阿里通义千问 - 对话模式")
    print("💡 输入 'exit' 或 'quit' 退出")
    print("💡 输入 'clear' 清空对话历史")
    print("=" * 50 + "\n")

    # 对话历史记录
    messages = []

    while True:
        try:
            # 获取用户输入
            user_input = input("👤 你：").strip()

            if not user_input:
                continue

            # 退出命令
            if user_input.lower() in ['exit', 'quit']:
                print("\n👋 再见！")
                break

            # 清空历史
            if user_input.lower() == 'clear':
                messages = []
                print("🧹 对话历史已清空！\n")
                continue

            # 添加用户消息到历史
            messages.append({"role": "user", "content": user_input})

            # 调用 API
            print("🤖 AI 思考中...", end="", flush=True)

            response = Generation.call(
                model="qwen-turbo",  # 可选：qwen-plus, qwen-max
                messages=messages,
                result_format="message"
            )

            # 清除"思考中"提示
            print("\r" + " " * 20 + "\r", end="", flush=True)

            # 处理响应
            if response.status_code == 200:
                # 获取 AI 回复
                ai_message = response.output.choices[0].message
                ai_content = ai_message.content

                # 添加到历史
                messages.append({"role": "assistant", "content": ai_content})

                # 打印回复
                print(f"🤖 AI：{ai_content}\n")
            else:
                print(f"\n❌ 错误：{response.code} - {response.message}\n")

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"\n❌ 发生错误：{str(e)}\n")

if __name__ == "__main__":
    setup_api_key()
    chat_with_qwen()
