import json
from openai import OpenAI
from config import get_es
from embedding import local_embedding
import jieba
import re
import requests
from config import RERANK_URL
import os
import pandas as pd

def elastic_search(text, es_index):
    es=get_es()
    key_words = get_keyword(text)


    keyword_query = {
        "bool": {
            "should": [
                {"match": {"description": {"query": keyword, "fuzziness": "AUTO"}}} for keyword in key_words
            ],
            "minimum_should_match": 1
        }
    }
    res_keyword = es.search(index=es_index, query=keyword_query)
    keyword_hits = [{'id': hit['_id'], 'description': hit['_source'].get('description'), 
                     'file_path':hit['_source'].get('file_path'),
                     'rank': idx + 1} for idx, hit in enumerate(res_keyword['hits']['hits'])]
    # print(keyword_hits)
    # keyword_hits = [] #test vector search

    embedding = local_embedding([text])
    vector_query = {
        "bool": {
            "must": [{"match_all": {}}],
            "should": [
                {"script_score": {
                    "query": {"match_all": {}},
                    "script": {
                        "source": "cosineSimilarity(params.queryVector, 'vector') + 1.0",
                        "params": {"queryVector": embedding[0]}
                    }
                }}
            ]
        }
    }
    res_vector = es.search(index=es_index, query=vector_query)
    
    # print(res_vector)
    
    vector_hits = [{'id': hit['_id'], 'description': hit['_source'].get('description'), 
                    'file_path':hit['_source'].get('file_path'),
                    'rank': idx + 1} for idx, hit in enumerate(res_vector['hits']['hits'])]
    
    # print(vector_hits)
    combined_results = hybrid_search_rrf(keyword_hits, vector_hits)
    # print(combined_results)
    return combined_results

def get_keyword(query):
    # 确保输入是字符串类型
    if not isinstance(query, str):
        print(f'[Get Keyword] Received non-string query: {query} (type: {type(query)}), converting to string')
        query = str(query) if query is not None else ''
    
    # 确保查询不为空
    if not query.strip():
        print('[Get Keyword] Empty query string, returning empty list')
        return []
    
    try:
        # 使用搜索引擎模式进行分词
        seg_list = jieba.cut_for_search(query)
        # Filter out stop words
        filtered_keywords = [word for word in seg_list if word not in stop_words]
        # logging.info('[Jieba Keywords Extraction] ' + ','.join(filtered_keywords))
        return filtered_keywords
    except Exception as e:
        print(f'[Get Keyword] Error processing query "{query}": {e}')
        return []
    
stop_words = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "与", "如何",
    "为", "得", "里", "后", "自己", "之", "过", "给", "然后", "那", "下", "能", "而", "来", "个", "这", "之间", "应该", "可以", "到", "由", "及", "对", "中", "会",
    "但", "年", "还", "并", "如果", "我们", "为了", "而且", "或者", "因为", "所以", "对于", "而言", "与否", "只是", "已经", "可能", "同时", "比如", "这样", "当然",
    "并且", "大家", "之后", "那么", "越", "虽然", "比", "还是", "只有", "现在", "应该", "由于", "尽管", "除了", "以外", "然而", "哪些", "这些", "所有", "并非",
    "例如", "尤其", "哪里", "那里", "何时", "多少", "以至", "以至于", "几乎", "已经", "仍然", "甚至", "更加", "无论", "不过", "不是", "从来", "何处", "到底", 
    "尽管", "何况", "不会", "何以", "怎样", "为何", "此外", "其中","怎么","什么","为什么","是否",'。', '？', '！', '.', '?', '!','，',','
])
    
    
def hybrid_search_rrf(keyword_hits, vector_hits, k=60):
    # Initialize score dictionary
    scores = {}
    
    # Process keyword hits
    for hit in keyword_hits:
        doc_id = hit['id']
        if doc_id not in scores:
            scores[doc_id] = {'score': 0, 'description': hit['description'], 'id': doc_id, 'file_path': hit['file_path']}
        scores[doc_id]['score'] += 1 / (k + hit['rank'])
    
    # Process vector hits
    for hit in vector_hits:
        doc_id = hit['id']
        if doc_id not in scores:
            scores[doc_id] = {'score': 0, 'description': hit['description'], 'id': doc_id, 'file_path': hit['file_path']}
        scores[doc_id]['score'] += 1 / (k + hit['rank'])
    
    # Sort documents by their RRF score and assign ranks
    ranked_docs = sorted(scores.values(), key=lambda x: x['score'], reverse=True)

    # Removing the timestamps
    for _, doc in enumerate(ranked_docs):
        timestamp_pattern = re.compile(r'\d{2}:\d{2}\.\d{3} --> \d{2}:\d{2}\.\d{3}')
        doc['description'] = re.sub(timestamp_pattern, '', doc['description'])    
        
    # Format the final list of results                      #去除image标签
    final_results = [{'id': doc['id'], 'description': doc['description'], 'file_path': doc['file_path'],'rank': idx + 1} for idx, doc in enumerate(ranked_docs)]
    # print(final_results)
    return final_results

def rerank(query, result_doc):

    res = requests.post(RERANK_URL, json={"query": query, "documents": [doc['description'] for doc in result_doc]}).json()
    if res and 'scores' in res and len(res['scores']) == len(result_doc):
        for idx, doc in enumerate(result_doc):
            result_doc[idx]['score'] = res['scores'][idx]
        
        # Sort documents by rerank score in descending order (highest scores first)
        result_doc.sort(key=lambda x: x['score'], reverse=True)
            
    return result_doc

def rag_fusion(query):
    prompt = f'''请根据用户的查询，将其重新改写为 2 个不同的查询。这些改写后的查询应当尽可能覆盖原始查询中的不同方面或角度，以便更全面地获取相关信息。请确保每个改写后的查询仍然与原始查询相关，并且在内容上有所不同。

用JSON的格式输出：
{{
    "rag_fusion":["query1","query2"]
}}

原始查询：{query}
'''
    # Call OpenAI ChatGPT 4o nano to generate query variations
    
    client = OpenAI()
    
    try:
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[
                {"role": "system", "content": "你是一个智能AI助手，专注于改写用户查询，并以 JSON 格式输出"},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        result = response.choices[0].message.content
        parsed_result = json.loads(result)
        return parsed_result.get("rag_fusion", [])
        
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return []

def coreference_resolution(query,chat_history):
    prompt = f'''目标：根据提供的用户与知识库助手的历史记录，做指代消解，将用户最新问题中出现的代词或指代内容替换为历史记录中的明确对象，生成一条完整的独立问题。

说明：
- 将用户问题中的指代词替换为历史记录中的具体内容，生成一条独立问题。

以JSON的格式输出
{{"query":["替换指代后的完整问题"]}}

以下是一些案例

----------
历史记录：
['user': Milvus是什么?
'assistant': Milvus 是一个向量数据库]
用户问题：怎么使用它？

输出JSON：{{"query":["怎么使用Milvus?"]}}
----------
历史记录：
['user': PyTorch是什么?
'assistant': PyTorch是一个开源的机器学习库，用于Python。它提供了一个灵活且高效的框架，用于构建和训练深度神经网络。
'user': TensorFlow是什么?
'assistant': TensorFlow是一个开源的机器学习框架。它提供了一套全面的工具、库和资源，用于构建和部署机器学习模型。]
用户问题: 它们的区别是什么？

输出JSON：{{"query":["PyTorch和TensorFlow的区别是什么？"]}}
----------
历史记录：
['user': 四川有哪些城市
'assistant': 1. 成都。 2. 绵阳。 3. 资阳。]
用户问题: 介绍一下第二个

输出JSON：{{"query":["介绍一下绵阳"]}}
----------
历史记录：
{chat_history}
用户问题：{query}

输出JSON：
''' 
    # Call OpenAI ChatGPT 4o nano to generate query variations
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "system", "content": "你是一个智能AI助手，专注于做指代消解，并以 JSON 格式输出"},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result.get("query")


def query_decompositon(query):
    prompt=f''' 
目标：分析用户的问题，判断其是否需要拆分为子问题以提高信息检索的准确性。如果需要拆分，提供拆分后的子问题列表；如果不需要，直接返回原问题。

说明：
- 用户的问题可能含糊不清或包含多个概念，导致难以直接回答。
- 为提高知识库查询的质量和相关性，需评估问题是否应分解为更具体的子问题。
- 根据问题的复杂性和广泛性，判断是否需要拆分：
  - 如果问题涉及多个方面（如比较多个实体、包含多个独立步骤），需要拆分为子问题。
  - 如果问题已集中且明确，无需拆分。
- 输出结果必须为 JSON 格式。请直接输出JSON，不需要做任何解释。

输出格式：
{{
  "query": ["子问题1", "子问题2"...] 
}}  

案例 1
---
用户问题: "林冲、关羽、孙悟空的性格有什么不同？"
推理过程: 该问题涉及多个实体的比较，需要分别了解每个实体的性格。
输出:
{{
  "query": ["林冲的性格是什么？", "关羽的性格是什么？", "孙悟空的性格是什么？"]
}}

案例 2
---
用户问题: "哪些OpenAI的前在职员工成立了自己的公司？"
推理过程: 解答需要先识别前员工，再判断谁创立公司，涉及多个步骤。
输出:
{{
  "query": ["OpenAI的前在职员工有哪些？", "谁成立了自己的公司？"]
}}

案例 3
---
用户问题: "Find environmentally friendly electric cars with over 300 miles of range under $40,000."
推理过程: 问题包含多个条件要求，需要拆分为具体的子问题以提高检索准确性。
输出:
{{
  "query": ["Which cars are environmentally friendly electric vehicles?", "Which electric vehicles have a range of over 300 miles?", "What electric vehicles are priced under $40,000?"]
}}

案例 4
---
用户问题: "如何设计一个智能家居系统并实时监控设备状态？"
推理过程: 问题包含两个独立方面（设计系统和监控状态），需要拆分。
输出:
{{
  "query": ["如何设计一个智能家居系统？", "如何实时监控智能家居系统的设备状态？"]
}}

案例 5
---
用户问题: "Covid对经济的影响是什么？"
推理过程: 问题集中且明确，无需拆分。
输出:
{{
  "query": []
}}

案例 6
---
用户问题: "LangChain和LangGraph的区别是什么？"
推理过程: 该问题涉及比较，可拆分为各自定义再加比较，以提高检索准确性。
输出:
{{
  "query": ["LangChain是什么？", "LangGraph是什么？"]
}}

用户问题:
"{query}"
'''
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "system", "content": "你是一个智能AI助手，专注于做查询拆分，并以 JSON 格式输出"},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result.get("query")

def find_relevant_files(query,reranked_results,top_k=5):
    systemInstruct = f'''你是一个善于分析Excel文件内容的专家，用户会向你提问，但用户一般非常傻，他们可能会提供很多Excel文件，但大多数和回答问题无关。
    你需要完全基于自己的判断，根据用户的问题，去判断需要使用哪些与问题有关的Excel文件'''
    prompt = f'''用户的问题：{query}
    以下是检索到的相关文件列表，一般只有第一个文件是相关的，但仍需要判断一下在{top_k}个文件中是否有多于一个文件可以用来回答用户的问题：
    {reranked_results}
    然后根据你的判断，输出JSON格式如下，输出本质上就是reranked_results的子集,且不需要包含score和id一类的信息，只需要包含
    file_path和description,并且不能对reranked_results里面的数据进行任何修改：
    {{"file_list":[{{"file_path":"从reranked_results中可以拿到对应的file_path，不要做任何修改",
    "description":"从reranked_results中拿出对应的description的原文，不要做任何修改"}},
    {{"file_path":"第二个相关文件，如果有的话，与上同理","description":"第二个相关文件的相关描述，与上同理"}},...]}}
    '''
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": systemInstruct},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result.get("file_list")

def add_questions(query, file_list):
    systemInstruct = f'''你是一个理解用户提问意图的专家，用户常常会提出一些质量不高的问题，模糊不清，过于简略缺乏细节，
    目的不明确，诸如此类。在提供给你用户提问相关的Excel文件列表之后，你需要根据用户的问题，重新扩写为一个质量更高，更清晰，更明确，更具体的问题。'''
    prompt = f'''用户原问题：{query}
    以下是相关的Excel文件列表,包含了文件路径和文件描述：
    {file_list}
    请结合上面文件列表中每一个相关文件的描述，再考察一下用户的原问题，看看这些文件可以回答哪些与用户原问题相关的问题，
    扩展成一组更明确，更具体，但必须仍然符合用户意图的问题，需注意：
    1，增加的问题一定要符合用户原问题的意图，不要产生意图偏差，或者与原意图无关
    2，基于相关文件能够提供哪些信息可以在不改变用户问题原意的基础上，将问题具体化
    3，可以增加但不减少用户问题中已经包含的信息，也就是用户本来只问了问题1，但是问题2是一个很好的补充，那么就可以根据
    相关文件里面具有的信息，增添问题。
    4，增加的问题数量不要太多，严格不超过4个，尽量少增加，但必须增加至少一个。
    5，每一个增加的问题必须与原问题有区别，不能是原问题的简单重复或者就是换了个讲法，每一个增加的问题之间也不能是彼此之间的简单重复或者换个意思说
    最终输出JSON格式如下：
    {{"question_list":["增加的问题1","增加的问题2",...]}}
    '''
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": systemInstruct},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result.get("question_list")

def generate_plan_new(query,question_list,file_list):
    systemInstruct = f'''你是一个善于分析Excel文件内容的专家，用户会向你提问，但用户一般提问水平不行，所以你还会得到一组
    与用户提问相关的问题列表，你需要结合用户的原问题和相关问题列表，以及所有提供给你的相关Excel文件，
    去判断这些Excel文件中的哪些表的哪些信息可以用来回答这些问题，然后清晰表述出来一个plan交给用户。这个plan必须显得
    像是只回答用户的原问题一样，不能让用户知道你实际上回答了整个相关问题列表，否则会显得用户很不会问问题，从而影响用户体验。'''
    prompt = f'''
    用户的问题：{query}
    相关的问题列表：{question_list}
    相关的Excel文件列表：{file_list}
    在拥有了以上所有问题，和所有相关的Excel文件之后，你需要去分析哪些文件中哪一个表，或者哪几个表里面的内容与问题最相关，
    然后根据每一个表的表头的每一列的含义，去分析每一列的数据应该如何使用来回答用户的问题。如果需要计算，需要强调比如你需要
    使用加和，排序，平均值，分组，趋势分析，图表分析，占比，等等方法来回答什么问题。
    然后，请根据你的分析，生成一个plan，这个plan需要按照以下格式以一个JSON返回：
    {{"文件列表和方案":[{{file_path:文件路径从file_list中可以拿到，
    方案：详尽描述要使用该文件的哪个表的哪些列的数据可以用来回答用户的问题，理由是什么，这些数据是直接使用，还是需要进行一些计算和分析，
    如果需要进行一些计算，那需要使用什么方法，计算公式之类的，都详尽表述出来。其中这些计算和分析实际上可以是回答用户原问题的，
    也可以是回答相关问题列表中的问题的，但是由于方案是要给用户看的，因此不能让用户明确看到相关问题列表，因为相关问题列表
    是后端生成的，应该对用户隐藏。所以方案描述需要显得很自然，就像是要回答用户的原问题因此我们打算使用什么信息，什么计算方法，
    来回答用户的原问题一样。}},
    {{file_path:文件路径从file_list中可以拿到，
    方案：与上同理}},
    ...
    ]}}'''
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": systemInstruct},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result

def generate_plan(query,reranked_results,top_k=3):
    systemInstruct = f'''
    你是一个善于分析Excel文件内容的专家，用户会向你提问，但用户一般非常傻，他们可能会提供很多Excel文件，但大多数和回答问题无关。
    你需要完全基于自己的判断，根据用户的问题，去判断需要使用哪些与问题有关的Excel文件，然后分析其中的内容应该如何使用来回答用户的问题，
    并清晰表述出来一个plan交给用户。
    '''
    prompt = f''' 
    用户的问题：{query}
    以下是检索到的相关文件列表，一般只有第一个文件是相关的，但仍需要判断一下在{top_k}个文件中是否有多于一个文件可以用来回答用户的问题：
    {reranked_results}
    然后在你判断需要使用哪些Excel文件之后，大概率只有一个Excel文件，你需要去分析文件中哪一个表，或者哪几个表里面的内容与用户
    的问题最相关，然后根据每一个表的表头的每一列的含义，去分析每一列的数据应该如何使用来回答用户的问题。
    然后，请根据你的分析，生成一个plan，这个plan需要按照以下格式以一个JSON返回：
    {{"文件列表和方案":[{{file_path:文件路径从reranked_results中可以拿到，
    方案：详尽描述要使用该文件的哪个表的哪些列的数据可以用来回答用户的问题，理由是什么，这些数据是直接使用，还是需要进行一些计算和分析，
    如果需要进行一些计算，那需要使用什么方法，计算公式之类的，都详尽表述出来}},
    {{file_path:文件路径从reranked_results中可以拿到，
    方案：详尽描述要使用该文件的哪个表的哪些列的数据可以用来回答用户的问题，理由是什么，这些数据是直接使用，还是需要进行一些计算和分析，
    如果需要进行一些计算，那需要使用什么方法，计算公式之类的，都详尽表述出来}},
    ...
    ]}}
    '''
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": systemInstruct},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    parsed_result = json.loads(result)
    return parsed_result

def generate_code(query,plan,top_k=5):
    systemInstruct = f'''
    你是一个善于分析Excel文件，并同时善于使用Python处理Excel文件的专家。
    你需要根据用户的问题，和应该如何使用Excel文件中的数据的plan，以及这份文件的一些示例数据，
    生成相应的Python代码来提取这些Excel中的数据和内容，由用户来执行并以此回答用户的问题。
    代码需要遵循以下核心原则：
专注代码：模型应直接输出可执行的 Python 代码，无需添加任何解释性文字或 Markdown 标记（如 ```python）。
结果导向：所有最终的分析结果或数据展示，都必须使用 print() 函数输出到控制台。
全面处理：如果 Excel 文件包含多个工作表（sheet），代码需要能遍历并处理所有符合条件的工作表。
代码规范与要求
标准库导入:

Pandas: 必须使用 import pandas as pd。同时，为了完整显示数据，应设置 pd.set_option('display.max_columns', None) 和 pd.set_option('display.max_rows', None)。
目的：确保在打印 DataFrame 时，所有行和列都能完整显示，避免因输出内容被截断而丢失关键信息。
Warnings: 必须使用 import warnings 并通过 warnings.simplefilter(action='ignore', category=Warning) 屏蔽不必要的警告信息。
目的：保持控制台输出的整洁性，让用户能专注于代码执行的核心结果，而不是被次要的警告信息干扰。
编码风格:

命名规范: 变量和函数命名应避免使用中文或特殊符号（如 #），以防范语法错误。
目的：保证代码的兼容性和可移植性，避免因编码问题或特殊字符与语法冲突而导致的潜在错误。
保持列名: 在处理数据时，必须保持原始列名中的特殊字符（如下划线、多空格）不变。
目的：维持数据的原始结构和上下文，确保后续操作或用户在核对数据时，列名与源文件完全一致。
稳健性:

异常处理: 生成的代码必须包含 try...except 等异常处理机制，确保程序的稳定性。
目的：防止程序因意外错误（如文件格式问题、数据类型不匹配）而中断执行，提高代码的容错能力。
数值转换: 在进行数值计算（如求和、排序）前，使用 pd.to_numeric(series, errors='coerce') 将数据列转换为数值类型，并忽略任何无法转换的错误。
目的：确保所有计算操作都在正确的数值类型上进行。errors='coerce' 会将无法转换的值设为 NaN（非数字），从而避免程序因个别脏数据而报错，保证了数据处理流程的顺畅。
弃用方法: 注意 DataFrame.fillna() 方法的 method 参数已不推荐使用，应采用其他方式填充。
目的：遵循库的最佳实践，确保代码在未来版本的 Pandas 中依然能够正常运行，提高代码的长期可维护性。
    '''
    prompt = f''' 
    用户的问题：{query}
    以下是需要用到的Excel文件列表和具体的执行方案，以及示例数据，请详细参考这些信息：
    '''
    file_list = [(item.get("file_path"),item.get("方案")) for item in plan.get("文件列表和方案", [])]
    for file_path,execute_plan in file_list:
        dfs = pd.read_excel(file_path, sheet_name=None)
        prompt += f"""文件名：{file_path},具体执行方案：{execute_plan}，以下是具体的表和数据的示例"""
        for sheet_name, df in dfs.items():
            prompt += f"""
            表名：{sheet_name}
            表头：{df.columns.tolist()}
            最开始的几行数据：{df.head(top_k).to_string()}
            最后的几行数据：{df.tail(top_k).to_string()}
            """
    prompt += f'''在充分参考了以上信息以后，按照核心原则去生成Python代码。代码需要完成以下功能：
    1，方案中包含的需提取或者计算的信息
    2，还需要明确指出使用了表中的哪些列的数据，或者哪些行的数据，以便溯源。
    '''
    
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": systemInstruct},
            {"role": "user", "content": prompt}
        ],
        #response_format={"type": "text"},
    )
    result = response.choices[0].message.content
    return result


if __name__ == '__main__':
    query = '能帮我找到苹果销量的相关信息吗'
    result_doc = elastic_search(query, 'test_index')

    # print("=== Initial Retrieval Results ===")
    # for idx, doc in enumerate(result_doc, 1):
    #     print(f"   Text: {doc['text'][:100]}{'...' if len(doc['text']) > 100 else ''}")


    reranked_results = rerank(query, result_doc)
    #print(reranked_results)
    # print("\n=== Reranked Results ===")
    # for idx, doc in enumerate(reranked_results, 1):
    #     print(f"   Text: {doc['text'][:100]}{'...' if len(doc['text']) > 100 else ''}")
    #     print(f"   Rerank Score: {doc.get('score', '-')}")
    #     print("-" * 60)
    file_list = find_relevant_files(query, reranked_results,top_k=5)
    print(file_list)
    question_list = add_questions(query, file_list)
    print(question_list)
    plan = generate_plan_new(query, question_list, file_list)
    print(plan)
    # code = generate_code(query, plan,top_k=3)
    # print(code)
    # print(rag_fusion(query))
    
    # 多轮对话场景：用户询问关于公司法的问题，然后询问相关细节
#     chat_history = """
# 'user': 高血压的症状有哪些？
# 'assistant': 高血压的常见症状包括头痛、头晕、心悸、胸闷、疲劳等。早期可能没有明显症状，但随着病情发展可能出现视力模糊、耳鸣等表现。
# 'user': 它的治疗方法是什么？
# """
#     # 测试指代消解：用户问"它还有哪些重要条款？"，这里的"它"应该指代"民法典"
#     query = "它的治疗方法是什么？"
#     print("=== 指代消解测试 ===")
#     print(f"原始查询: {query}")
#     print(f"聊天历史: {chat_history}")
#     print(f"消解结果: {coreference_resolution(query, chat_history)}")




    # query = "Find affordable smartphones with 5G connectivity, over 4000mAh battery, and excellent camera quality under $500."
    # print(f"原始查询: {query}")
    # print(f"拆分结果: {query_decompositon(query)}")
    # pass