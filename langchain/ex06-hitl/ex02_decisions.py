from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from llm_config import get_llm

@tool
def send_email(to: str, subject: str, body: str) -> str:
    '''
        이메일을 발송한다. 실제로 메일이 보내지는 작업이다.
        Args:
            to: 받는 사람 이메일 주소
            subject: 메일 제목
            body: 메일 본문
    '''
    print(f'[메일] to: {to} / 제목: {subject}')
    return f'{to}에게 메일을 발송했습니다.'

agent = create_agent(
    model=get_llm(),
    tools=[send_email],
    system_prompt='''
        당신은 업무 비서입니다.
        간략하게 100자 이내의 한 줄로만 답변하세요.
    ''',
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={'send_email':{
                'allowed_decisions':['approve', 'edit', 'reject']
            }},
            description_prefix='도구 실행 승인이 필요합니다!'
        )
    ],
    checkpointer=InMemorySaver()
)

def run(question: str, thread_id: str):
    print('--'*50)
    print(f'[질문] {question}')
    config = {'configurable':{'thread_id': thread_id}}
    result = agent.invoke({'messages':[{'role':'user', 'content':question}]}, config)
    print('--'*50)
    print(result['__interrupt__'])

    # type_print(result) # AIMessage에서 send_email이 호출되어서 멈춘 것을 확인할 수 있음
    # result = agent.invoke(Command(resume={'decisions':
    #                                       [{'type':'reject', 'message':'사용자가 발송을 취소함.'}]
    #                                     }), config)
    # print('--'*50)
    # print(result['messages'][-1].content)

    role = [] # 사용자가 선택할 수 있는 값들
    if '__interrupt__' in result:
        req = result['__interrupt__'][0].value
        print('--- 앞으로 할 일 ---')
        for ai in req['action_requests']:
            print(f'{ai['name']}, {ai['args']}')

        print('--- 사용자 선택 ---')
        for r in req['review_configs']:
            print(r['action_name'], r['allowed_decisions'])
            role = r['allowed_decisions']

        print('--- 선택하기 ---')
        choice = input(f'입력({role}): ')
        if choice == 'approve':
            decision = {'type':'approve', 'message':'사용자가 발송을 승인했습니다.'}
            
        elif choice == 'edit':
            key = input('고칠 항목의 key를 입력하시오(to/subject/body): ')
            value = input(f'새 {key} 값을 입력하시오: ')

            action = req['action_requests'][0]
            new_args = {**action['args'], key:value}
            decision = {
                'type':'edit',
                'edited_action':{'name':action['name'], 'args':new_args}
            }

        elif choice == 'reject':
            reason = input(f'거절 사유를 입력하시오: ')
            decision = {'type':'reject', 'message':reason}

        result = agent.invoke(Command(resume={'decisions':[decision]}), config)
        print(f'최종 답변: {result['messages'][-1].content}')

def type_print(result):
    for m in result['messages']:
        print('--'*50)
        print(f'{m.type}: {m.content}')

if __name__ == '__main__':
    run('test@test.com으로 내일 회의 10시라고 메일 보내줘', 'user_01')