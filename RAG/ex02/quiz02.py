import os
from langchain_text_splitters import RecursiveCharacterTextSplitter 
# 긴 글을 작은 조각으로 나누는 도구
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings
import time


emb = BedrockEmbeddings(model_id= os.getenv("BEDROCK_EMBEDDING_ID"))

start = time.time()
vs = FAISS.load_local("faiss_index",emb,index_name="quiz02", allow_dangerous_deserialization=True)
end = time.time() - start

vs.save_local("faiss_index",index_name="quiz02")

q = "실손 보험은 어떤 치료비를 보장하나요?"

results = vs.similarity_search_with_score(q,k=3)
# print(results)

print(f"[검색어]{q}")
print(f"[검색 결과 수]{len(results)}")
for d,s in results:
    # print(f"dddddd?? {d}, ssssss{s}")
    print(f"{s:.3f} | 출처: {d.metadata["doc_id"]}({d.metadata["product_type"]})")
    print(f"{d.page_content}")
    print("=="*20)
    # print(f"{d.}")
