import os
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
vs = FAISS.load_local('faiss_index', emb, index_name='filter',
                      allow_dangerous_deserialization=True)
filter = {'$and': [
    {'cat':{'$eq':'복지'}},
    {'status':{'$eq':'published'}}
]}

result = vs.similarity_search_with_score(   # 점수가 낮을수록 유사한 값
    '육아휴직 내용 알려줘.', k=3, fetch_k=100, filter=filter, score_threshold=0.9
)
for d, s in result:
    print(f'{d.page_content}: {s:.2f}')

result = vs.similarity_search_with_relevance_scores(    # 점수가 높을수록 유사한 
    '육아휴직 내용 알려줘.', k=3, fetch_k=100, filter=filter, score_threshold=0.3
)
for d, s in result:
    print(f'{d.page_content}: {s:.2f}')