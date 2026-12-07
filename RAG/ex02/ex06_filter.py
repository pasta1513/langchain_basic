import os
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
vs = FAISS.load_local('faiss_index', emb, index_name='filter',
                      allow_dangerous_deserialization=True)
result = vs.similarity_search_with_score(
    # 최대 100개 후보 -> cat=복지 문서만 남기고 -> 유사도 높은 3개 반환
    '규정 알려줘.', k=3, fetch_k=100, filter={'cat':'복지'}
)
print(len(result))
print(result)

# Document, np.@@(점수 score)
for d, s in result:
    print(f'{d.metadata['cat']} - {d.page_content}')

result = vs.similarity_search(
    '규정 알려줘.', k=3, fetch_k=100, filter={'cat':'복지'}
)
# 위의 result와 달리 점수를 함께 가져오지 않기 때문에 tuple이 아닌 Document로 들어옴
print(type(result[0]))
print('--'*60)

filter = {'level':{'$gte':4}}
filter2 = {'level':{'$lt':2}}
filter3 = {'cat':{'$in':['복지', '인사']}}
filter4 = {'cat':{'$nin':['복지', '인사']}}
filter5 = {'$not':{'cat':{'$eq':'보안'}}}
filter6 = {'$and':[{'cat':{'$eq':'보안'}}, {'level':{'$lt':5}}]}
filter7 = {'$or':[{'cat':{'$eq':'보안'}}, {'level':{'$lt':2}}]}
result = vs.similarity_search(
    '규정 알려줘.', k=10, fetch_k=100, filter=filter7
)
for d in result:
    print(f'{d.metadata['cat']} - level {d.metadata['level']} - {d.page_content}')

print(vs.index.ntotal)
result = vs.similarity_search(
    '규정 알려줘.', k=vs.index.ntotal, filter=None
)
print(len(result))