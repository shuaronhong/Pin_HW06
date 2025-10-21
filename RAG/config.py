from elasticsearch import Elasticsearch
import time

class ElasticConfig:
    url='http://localhost:9200'
    
    
def get_es():
    while True:
        try:   
            #AHHzF5e3 
            es = Elasticsearch([ElasticConfig.url],api_key="TzRLUkFwb0JuUlI1ekRvYWo5bnU6VXUxQ2dva1E5M0tONEVEazcxLWIwUQ==") 
            return es
        except:
            print('ElasticSearch conn failed, retry')
            time.sleep(3)
            
EMBEDDING_URL="http://test.2brain.cn:9800/v1/emb"
RERANK_URL="http://test.2brain.cn:2260/rerank"
