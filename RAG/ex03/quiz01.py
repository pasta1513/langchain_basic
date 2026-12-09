from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from mecab import MeCab

from bedrock_config import get_emb

m = MeCab()

def tokenize(text):
    return [w for w, t in m.pos(text) if 'JK' not in t and t != 'SF']

emb = get_emb()
vs = FAISS.load_local('faiss_index', emb, index_name='quiz06',
                      allow_dangerous_deserialization=True)
stored_docs = list(vs.docstore._dict.values())

top_k = 3

bm25 = BM25Retriever.from_documents(stored_docs, k=top_k, preprocess_func=tokenize)
retriever = vs.as_retriever(search_kwargs={'k':top_k})
ensemble = EnsembleRetriever(retrievers=[bm25, retriever], weights=[0.4, 0.6])

while True:
    q = input('질문을 입력하세요. (종료: q) > ')
    if q in ('q', ''):
        print('종료합니다.')
        break
    print('--'*60)
    print(f'[질문] {q}')
    print('--- bm25 확인 ---')
    print(bm25.invoke(q)[0].page_content)

    print('--- 벡터 DB 확인 ---')
    print(retriever.invoke(q)[0].page_content)

    print('--- 하이브리드 확인 ---')
    print(ensemble.invoke(q)[0].page_content)