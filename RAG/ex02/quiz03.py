import os
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
vs = FAISS.load_local('faiss_index', emb, index_name='filter',
                      allow_dangerous_deserialization=True)

filter1 = {'$and':[{'cat':'복지'}, {'status':'published'}]}
result1 = vs.similarity_search(
    '규정 알려줘.', k = vs.index.ntotal, filter=filter1
)
print('----- result1 -----')
for r in result1:
    print(f'cat: {r.metadata['cat']}, status: {r.metadata['status']}')

filter2 = {'$and':[{'$not':{'cat':'보안'}}, {'year':{'$gte':2023}}]}
result2 = vs.similarity_search(
    '규정 알려줘.', k = vs.index.ntotal, filter=filter2
)
print('----- result2 -----')
for r in result2:
    print(f'cat: {r.metadata['cat']}, year: {r.metadata['year']}')

filter3 = {'$or':[{'level':{'$gte':3}}, {'dept':'총무'}]}
result3 = vs.similarity_search(
    '규정 알려줘.', k = vs.index.ntotal, filter=filter3
)
print('----- result3 -----')
for r in result3:
    print(f'level: {r.metadata['level']}, dept: {r.metadata['dept']}')

filter4 = {'$and':[{'level':{'$lt':4}}, {'$not':{'status':'archived'}}]}
result4 = vs.similarity_search(
    '규정 알려줘.', k = vs.index.ntotal, filter=filter4
)
print('----- result4 -----')
for r in result4:
    print(f'level: {r.metadata['level']}, status: {r.metadata['status']}')