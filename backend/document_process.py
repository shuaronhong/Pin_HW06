from config import get_es
from embedding import local_embedding
import time
import tiktoken
import sys
sys.path.append('D:/Development/Pin_HW06/')
from preprocessing.summarize_clean import summarize_clean
import os

def process_excel(es_index, file_path):
    es = get_es()#如果报错则使用PyMuPDFLoader处理pdf文件
    summary = summarize_clean(file_path)
    print(summary)
    embeddings = local_embedding([summary])
    body = {
                    'description': summary,
                    'vector': embeddings[0],
                    'file_path': file_path
                }
    retry = 0
    while retry <= 5:
        try:
            # print(body)
            es.index(index=es_index, body=body) #写入elastic
            break
        except Exception as e:
            print(f'[Elastic Error] {str(e)} retry')
            retry += 1
            time.sleep(1)
            
def num_tokens_from_string(string):   
    encoding = tiktoken.get_encoding('cl100k_base')
    num_tokens = len(encoding.encode(string))
    return num_tokens



if __name__ == '__main__':
    EXCEL_BASE_PATH = 'D:/Development/Pin_HW06/Excel/output/'
    EXCEL_FILES = os.listdir(EXCEL_BASE_PATH)
    for file in EXCEL_FILES:
        process_excel('test_index', os.path.join(EXCEL_BASE_PATH, file))
    #process_excel('test_index', '刑事诉讼法.pdf')