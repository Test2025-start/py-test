from openai import OpenAI
import os

#创建模型
client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("OPENAI_API_KEY")
)
#调用模型
respond=client.chat.completions.create(
    model="qwen3.6-plus",
    messages=[
        {"role":"system","content":"你是一个Python专家，回答简洁，话不多"},
        {"role":"assistant","content":"我是一个Python专家，回答简洁，话不多"},
        {"role":"user","content":"用py写一段计算1到100和的代码"},
    ]
)
#返回输出
print(respond.choices[0].message.content)
