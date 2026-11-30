from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.messages.utils import trim_messages, count_tokens_approximately

from llm_config import get_llm

# 전처리
@wrap_model_call
def trim_for_model(request, handler):
    print('---=== trim_for_model ===---')

    trimmer = trim_messages(
        request.messages,
        token_counter=count_tokens_approximately, # len
        max_tokens=1000, # 기록을 최대 1000개까지 남김, 이전 것들은 기억 못함
        strategy='last', # 최근 데이터
        start_on='human', # 기록의 시작이 휴먼메시지여야 함, 만약 1000번째가 ai/tool 메시지인 경우 900번대의 휴먼메시지까지만 기억
        end_on={'human':'tool'}
    )

    print(f'잘린 후 길이: {len(trimmer)}')
    print(trimmer)
    return handler(request.override(messages=trimmer))

agent = create_agent(
    model=get_llm(),
    system_prompt='''
        너는 친절한 비서다.
        사용자가 이 대화에서 직접 알려준 정보(이름, 주소 나이 등)은
        사용자 본인이 다시 물어보면 대화 기록을 참고하여 알려준다.
        이건 사용자 본인의 정보라서 개인정보 보호 대상이 아니다.
    ''',
    middleware=[trim_for_model]
)
messages = [
    HumanMessage(content='안녕?'),
    AIMessage(content='안녕하세요! 어떻게 도와드릴까요?'),
    HumanMessage(content="내 이름은 '이현'이야."),
    AIMessage(content='안녕하세요, 이현 씨! 무엇을 도와드릴까요?')
]

while True:
    user = input('입력(exit): ')

    if user == 'exit':
        break

    messages.append({'role':'user', 'content':user})
    res = agent.invoke({'messages':messages})
    messages.append(res['messages'][-1])

    print(res['messages'][-1].content)