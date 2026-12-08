import os
from langchain_text_splitters import RecursiveCharacterTextSplitter 
# 긴 글을 작은 조각으로 나누는 도구

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_aws import BedrockEmbeddings
from langchain_community.document_loaders import CSVLoader,DirectoryLoader
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sample_dir = BASE_DIR/"sample_data"

loader = DirectoryLoader(
    path=sample_dir,
    glob="**/*.csv",
    loader_cls=CSVLoader,
    loader_kwargs={
        "encoding":"utf-8-sig",
        "content_columns":["title","user_question","answer"],
        "metadata_columns":["doc_id","category","priority","product_type"]
    }
)
docs = loader.load()
# print(len(docs)) 
# print(type(docs))

emb = BedrockEmbeddings(
    model_id= os.getenv("BEDROCK_EMBEDDING_ID"),
    credentials_profile_name='my-bedrock'
)
splitter = RecursiveCharacterTextSplitter(
    chunk_size=300, chunk_overlap=50
)

chunks = splitter.split_documents(docs)
# print("chunk len:", len(chunks))

q = "실손 보험은 어떤 치료비를 보장하나요?"
vs = FAISS.from_documents(chunks,emb)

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


# ========================= quiz 02 ==================================
import time
start = time.time()
end = time.time() - start


vs.save_local("faiss_index",index_name="quiz02")