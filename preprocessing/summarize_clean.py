import openai
import os
import pandas as pd

def summarize_clean(file_path):
    openai.api_key = os.getenv("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=openai.api_key)
    file_name = os.path.basename(file_path)
    dfs = pd.read_excel(file_path, sheet_name=None)
    prompt = f"""我提供给你一个Excel文件的局部数据，一个文件可能包含多个表，每个表包含表头和最开始的几行数据，
    最后的几行数据，以及基于这些数据的一些统计信息，
    请根据这些信息，生成一个简洁明了的摘要，用于后续的RAG系统检索。数据本身如下：
    文件名：{file_name}
    """
    for sheet_name, df in dfs.items():
        prompt += f"""
        表名：{sheet_name}
        表头：{df.columns.tolist()}
        最开始的几行数据：{df.head(5).to_string()}
        最后的几行数据：{df.tail(5).to_string()}
        """
    prompt += f"""最终生成的摘要请就以一段纯文字的形式返回，尽量控制在200字附近，必须按照以下格式：
    {{文件名：与输入的文件名一致，
    表信息：[{{表名：表名1，表头：表头1需包含所有的列名，表概要：表1内容概要}}，{{表名：表名2，表头：表头2需包含所有的列名，表概要：表2内容概要}}，...]
    }}
    """
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "你是一个擅长分析Excel数据表的专家"},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    file_path = "D:/Development/Pin_HW06/Excel/output/Public_Budget_clean.xlsx"
    summary = summarize_clean(file_path)
    print(summary)