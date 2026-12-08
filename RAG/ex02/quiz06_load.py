import os
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings, ChatBedrockConverse
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
vs = FAISS.load_local('faiss_index', emb, index_name='quiz06',
                      allow_dangerous_deserialization=True)
retriever = vs.as_retriever(
    search_type = 'similarity_score_threshold',
    search_kwargs={'k':3, 'fetch_k':100,
                   'filter':None, 'score_threshold':0.5}
)

def format_docs(docs):
    if not docs:
        return '관련 문서 없습니다.'
    return '\n\n'.join(d.page_content for d in docs)

llm = ChatBedrockConverse(
        model=os.getenv('BEDROCK_MODEL_ID'),
        region_name=os.getenv('AWS_DEFAULT_REGION'),
        credentials_profile_name='my-bedrock',
        max_tokens=512,
        temperature=0
    )
prompt = ChatPromptTemplate.from_messages([
    ('system', '''
        사용자의 질문에 대한 답을 추출한다.
        다른 말은 덧붙이지 않고, 질문에 대한 답만 자료 내에서 찾아 추출한다.
        [자료]
        {context}
    '''),
    ('human', '{question}')
])

chain = (
    RunnableParallel({'context': retriever | format_docs,
                      'question': RunnablePassthrough()})
    | prompt | llm | StrOutputParser()
)

question = input('user input: ')
for doc, score in vs.similarity_search_with_score(question, k=3):
    print(f'{score:.3f} | 출처: {doc.metadata['doc_id']}({doc.metadata['category']})\n{doc.page_content}\n')

answer = chain.invoke(question)
print(answer)