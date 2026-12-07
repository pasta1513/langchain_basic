# pip install faiss-cpu -> 백터 디비 설치 
# 환경 변수에 BEDROCK_EMBEDDING_ID=amazon.titan-embed-text-v2:0 추가

import os
from langchain_community.vectorstores import FAISS # 벡터를 저장하고 유사한 내용을 검색하는 DB
from langchain_core.documents import Document
from langchain_aws import BedrockEmbeddings

emb = BedrockEmbeddings(
    model_id=os.getenv("BEDROCK_EMBEDDING_ID")
)
texts = ["임베딩 확인","12345"]
vector = emb.embed_documents(texts)
print(vector)
print(len(vector))
print(len(vector[0]))
print(len(vector[1]))

docs = [
    Document(page_content="연차 휴가는 연 15일이다.", metadata={"source":"사규"}),
    Document(page_content="병가는 진단서 제출 시 인정된다.", metadata={"source":"사규"}),
    Document(page_content="USB 사용은 보안상 금지된다.", metadata={"source":"보안"}),
    Document(page_content="점심시간은 12시부터 13시까지다.", metadata={"source":"사규"}),
    ]

vs = FAISS.from_documents(docs, emb) # 문서를 백터로 변환 후 FAISS DB 저장
print("저장 문서 확인:",vs.index.ntotal)
q = "점심시간 어떻게 되니"

results = vs.similarity_search_with_score(q, k=3) #점수가 낮을 수록 유사함 / 유사하든 유사하지 않든 무조건 3개는 꺼내옴
print(results)

for d, s in results:
    print(f"{s:.3f}: {d.page_content}")

# Embedding = 글을 컴퓨터가 이해할 수 있는 숫자(벡터)로 변환
# Vector = 글의 의미를 숫자로 표현한 데이터
# embed_documents() = 여러 문장을 벡터로 변환
# FAISS = 벡터를 저장하고 비슷한 내용을 찾아주는 DB
# FAISS.from_documents() = 문서를 임베딩해서 DB에 저장
# similarity_search() = 질문과 비슷한 문서 검색
# similarity_search_with_score() = 검색 결과와 유사도 점수까지 반환
# k = 검색해서 가져올 문서 개수
# score = 여기서는 숫자가 낮을수록 더 유사함