from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from mecab import MeCab

from bedrock_config import get_emb, get_llm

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

def format_docs(docs):
    return '\n\n'.join(d.page_content for d in docs)

llm = get_llm()
prompt = ChatPromptTemplate.from_messages([
    ('system', '''
        당신은 사내 규정 안내 도우미입니다.
        아래 문서에 있는 내용만 근거로 답하세요.
        문서에 없는 내용은 "관련 규정을 찾을 수 없습니다"라고 답하세요.
        답변은 한국어로 300글자 이내로 작성하세요.
        [문서]
        {context}
    '''),
    ('human', '{question}')
])
chain = (
    {'context':ensemble | format_docs,
     'question':RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)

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

    answer = chain.invoke(q)
    print('--- 최종 확인 ---')
    print(answer)