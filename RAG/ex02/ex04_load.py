import time
import os
from langchain_community.vectorstores import FAISS 
from langchain_aws import BedrockEmbeddings

emb = BedrockEmbeddings(
    model_id=os.getenv("BEDROCK_EMBEDDING_ID")
)

print("== 임베딩 시작 ==")
start = time.time()
vs = FAISS.load_local(
    "faiss_index", # 저장된 벡터 db 폴더 경로
    emb, # 검색 임베딩
    index_name="sample", # 불러올 인덱스 
    allow_dangerous_deserialization=True # 저장된 파일의 역직렬화를 허용
)

end = time.time() - start
print("종료:",end)

print(vs.similarity_search_with_score("질문",k=1))

# FAISS.load_local() = 로컬에 저장된 벡터 DB 불러오기
# save_local() = 저장하기 / load_local() = 불러오기
# emb = 저장할 때와 동일한 임베딩 모델을 사용해야 함
# allow_dangerous_deserialization = 저장 파일을 역직렬화하도록 허용
# k=1 = 가장 유사한 문서 1개 가져오기