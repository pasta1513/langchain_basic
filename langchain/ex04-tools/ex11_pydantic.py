from pydantic import BaseModel, Field
from langchain.agents import create_agent

from llm_config import get_llm
from tools import multify

class CalcAnswer(BaseModel):
    '''계산 결과'''
    result: int = Field(description='계산 결과 숫자')
    explain: str = Field(description='계산 과정 한 줄 설명')

class GeneralAnswer(BaseModel):
    '''계산이 필요 없는 일반 질문에 대해 답변한다.'''
    origin: str = Field(description='사용자 질문. 원본 내용 그대로.')
    ai_msg: str = Field(description='사용자 질문에 대한 한 줄 답변.')

agent = create_agent(
    model=get_llm(),
    tools=[multify],
    system_prompt='간략하게 한 줄로 답변한다.',
    response_format=CalcAnswer | GeneralAnswer
)

questions = [
    '3 곱하기 9',
    '잘 지내?'
]

# res = agent.invoke({
#     'messages':[{
#         'role':'user',
#         'content':questions[0]
#     }]
# })
# print(res['structured_response'])
# print('--'*50)

# res = agent.invoke({
#     'messages':[{
#         'role':'user',
#         'content':questions[1]
#     }]
# })
# print(res['structured_response'])

def ask(question: str):
    res = agent.invoke({
        'messages':[{
            'role':'user',
            'content': question
        }]
    })

    return res['structured_response']

for q in questions:
    answer = ask(q)

    if isinstance(answer, CalcAnswer):
        print(f'[계산 결과] {answer}')
    elif isinstance(answer, GeneralAnswer):
        print(f'[일반 대화] {answer}')