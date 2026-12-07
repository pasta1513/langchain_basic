import os
from langchain_community.vectorstores import FAISS
from langchain_aws import BedrockEmbeddings, ChatBedrockConverse
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
vs = FAISS.load_local('faiss_index', emb, index_name='filter',
                      allow_dangerous_deserialization=True)
USERS = {
    '신입사원': {'clearance':1, 'dept':'총무'},
    '팀장': {'clearance':3, 'dept':'인사'},
    '임원': {'clearance':5, 'dept':'경영', 'all_access':True}
}
llm = ChatBedrockConverse(
        model=os.getenv('BEDROCK_MODEL_ID'),
        region_name=os.getenv('AWS_DEFAULT_REGION'),
        credentials_profile_name='my-bedrock',
        max_tokens=512,
        temperature=0
    )
prompt = ChatPromptTemplate.from_messages([
    ('system', '''
        사용자의 요청에서 조회할 부서를 추출한다.
        실존하는 부서는 다음과 같다.
        총무, 인사, IT, 법무.
        여러 부서를 요청 시 실존하는 부서에 한하여 쉼표로 나열한 뒤 모두 추출한다.
        아무것도 입력하지 않을 시 추출 대상을 전체 부서로 한다.
        존재하지 않는 부서, 혹은 불명확한 부서의 경우 추출하지 않는다.

        오직 부서명만 출력한다.
    '''),
    ('human', '{question}')
])
chain = prompt | llm | StrOutputParser()

user = input('신입사원 / 팀장 / 임원: ')
if not user:
    raise ValueError('존재하지 않는 직급입니다.')
level = USERS[user]['clearance']
if user == '임원':
    question = input('조회할 부서를 말해주세요.(전체는 엔터): ')
    dept = chain.invoke({'question':question}) # 여기서 문자열로 들어온 걸
    dept = [d.strip() for d in dept.split(',')] # 여기서 나눠서 배열로
    depts = ['총무', '인사', 'IT', '법무']
    if dept == ['']:
        dept = ['전체']
    if '전체' in dept:
        filter = {'level': {'$lt': level+1}}
    elif all(d in depts for d in dept):
        filter = {'$and':[
            {'level':{'$lt':level+1}},
            {'$or': [{'dept':d} for d in dept]}
        ]}
    print(f'선택 부서: {dept}')
else:
    dept = USERS[user]['dept']
    filter = {'$and':[{'level':{'$lt':level+1}}, {'dept':dept}]}

print(f'-- {user} - level: {level}, dept: {dept} --')
result = vs.similarity_search(
    '규정 알려줘.', k = vs.index.ntotal, filter = filter
)
for r in result:
    print(f"page_content='{r.page_content}', metedata={r.metadata}")