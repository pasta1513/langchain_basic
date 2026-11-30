from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain_core.messages import HumanMessage, AIMessage

from llm_config import get_llm

agent = create_agent(
    model=get_llm(),
    system_prompt='''
        너는 친절한 ai 비서다.
    ''',
    middleware=[
        SummarizationMiddleware(
            model=get_llm(), # 압축에 사용할 모델
            trigger=('messages', 8), # 압축 시점: msg가 8개가 넘을 때
            keep=('messages', 4), # 원본 유지 개수: 4, 나머지는 압축
            summary_prompt='다음 대화에서 사용자 정보와 핵심 내용을 한글로 짧게 요약해서 작성해.'
        )
    ]
)
messages = [
    HumanMessage(content="내 이름은 '이현'이야."),
    AIMessage(content='안녕하세요, 이현 씨! 무엇을 도와드릴까요?'),
    HumanMessage(content='내 이름을 기억해?'),
    AIMessage(content='네, 이현 씨의 이름을 기억했습니다.'),
    
    HumanMessage(content='오늘 점심 메뉴 추천해줘.'),
    AIMessage(content='새우를 가득 넣은 토마토 파스타는 어떠세요?'),
    HumanMessage(content='오늘 날씨는 어때?'),
    AIMessage(content='기온은 별로 낮지 않지만 바람으로 인해 추울 수 있어요.')
]

while True:
    msg = input('입력(1-요약 확인, exit): ')

    if msg == 'exit':
        break
    elif msg == '1':
        print(f'현재 메시지: {len(messages)}')

        for m in messages:
            print('--'*50)
            print(f'{m.type}: {m.content}')
    else:
        messages.append(HumanMessage(content=msg))
        res = agent.invoke({'messages':messages})
        messages.append(res['messages'][-1])
        messages = res['messages']
        print(res['messages'][-1].content)

    print('=='*50)