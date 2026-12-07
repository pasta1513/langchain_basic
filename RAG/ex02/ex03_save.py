import time
import os

from langchain_community.vectorstores import FAISS # 벡터를 저장하고 검색하는 db
from langchain_aws import BedrockEmbeddings 
from langchain_core.documents import Document

docs = [
    Document(page_content="연차 휴가는 연 15일이다.", metadata={"source":"사규"}),
    Document(page_content="병가는 진단서 제출 시 인정된다.", metadata={"source":"사규"}),
    Document(page_content="USB 사용은 보안상 금지된다.", metadata={"source":"보안"}),
    Document(page_content="점심시간은 12시부터 13시까지다.", metadata={"source":"사규"}),
]

emb = BedrockEmbeddings(
    model_id=os.getenv("BEDROCK_EMBEDDING_ID")
)

print("== 임베딩 시작 ==")
start = time.time() #  작업 시작 시간
vs = FAISS.from_documents(docs, emb) # 문서를 숫자 벡터로 변환 -> faiss db
end = time.time() - start
print("== 종료: ==",end)

print(vs.similarity_search_with_score("질문",k=1)) # 질문과 유사한 문서 1개
vs.save_local("faiss_index",index_name="sample") #faiss db를 로컬 폴더 -> 파일 저장
print("저장완료: faiss_index/sample") 

# time.time() = 현재 시간 확인 (실행 시간 측정에 사용)
# FAISS.from_documents() = 문서를 임베딩해서 벡터 DB 생성
# save_local() = 만들어진 벡터 DB를 내 컴퓨터에 저장
# "faiss_index" = 저장할 폴더 이름
# index_name = 저장할 인덱스 파일 이름