from config import get_es

def create_elastic_index(index_name):
    es=get_es()
    mappings = {
                "properties": {
                    "description": {
                        "type": "text"
                    }, 
                    "vector": {
                        "type": "dense_vector",
                        "dims": 1024,
                        "index": True,
                        "similarity": "cosine"
                        },
                    "file_path": {
                        "type": "text"
                    }
                    #metadata filtering
                    # "file_name": {
                    #     "type": "text"
                    # },
                    # "page": {
                    #     "type": "integer"
                    # },
                    # "chapter": {
                    #     "type": "text"
                    # },
                    # "doc_type": {
                    #     "type": "text"
                    # },
                    # "language": {
                    #     "type": "text"
                    # },
                    # "file_id": {
                    #      "type": "long"
                    # },  

                    }
                }
    #创建elastic
    try:
        es.indices.create(index=index_name, mappings=mappings)
        print('[Create Vector DB]' + index_name + ' created')
    except Exception as e:
        print(f'Create Vector DB Exception: {e}')

def delete_elastic_index(index_name):
    es=get_es()
    es.indices.delete(index=index_name)
    print('[Delete Vector DB]' + index_name + ' deleted')

def get_elasticsearch_index_mappings(index_name):
    es=get_es()
    if not es.indices.exists(index=index_name):
        print(f"Elasticsearch index {index_name} does not exist")
        return
    return es.indices.get_mapping(index=index_name)

def put_elasticsearch_new_properties(index_name, properties):
    es=get_es()
    if not es.indices.exists(index=index_name):
        print(f"Elasticsearch index {index_name} does not exist")
        return
    
    es.indices.put_mapping(index=index_name, properties=properties)
    print(f"Elasticsearch index {index_name} new properties added successfully")

if __name__ == '__main__':
    create_elastic_index('test_index')
    #delete_elastic_index('test_index')