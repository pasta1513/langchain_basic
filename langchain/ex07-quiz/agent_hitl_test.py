import json

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from db_test import create_table
from tools_test import TOOLS
from agent_test import SAMPLES, make_prompt
from llm_config import get_llm

INTERRUPT_ON = {
    'save_minutes':{'allowed_decisions':
                    ['approve', 'edit', 'reject']}
}

def build_agent(checkpointer):
    return create_agent(
        model=get_llm(),
        tools=TOOLS,
        system_prompt=make_prompt(),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on=INTERRUPT_ON,
                description_prefix='DB 변경 작업 승인 필요'
            ),
            SummarizationMiddleware(
                model=get_llm(),
                trigger=('tokens', 4000),
                keep=('messages', 10)
            )
        ],
        checkpointer=checkpointer
    )

def ask_decision(req: dict):
    print('--- ask decision ---')
    print(req)
    print('--'*50)
    print(f'{req['name']} 승인을 기다립니다!')
    print('--'*50)
    print(json.dumps(req['args'], ensure_ascii=False, indent=2))
    print('--'*50)
    choice = input('승인(a) / 수정(e) / 거절(r): ')
    if choice == 'a':
        return {'type':'approve'}
    elif choice == 'e':
        print('--- 수정 ---')
        key = input('수정할 key 입력: ')
        value = input(f'{key}에 들어갈 내용 입력: ')
        req['args'][key] = value

        return {'type':'edit',
                    'edited_action':{
                        'name':req['name'],
                        'args':req['args']
                    }
                }
    elif choice == 'r':
        reason = input('거절 사유를 입력하세요: ')
        return {'type':'reject', 'message':reason}

def run(agent, payload, config):
    result = agent.invoke(payload, config)
    # print('--- 최종 결과 ---')
    # print(result)
    print('--'*50)
    # print(result['messages'][-1].content)
    if '__interrupt__' in result:
        requests = result['__interrupt__'][0].value['action_requests']
        print(requests)
        decision = ask_decision(requests[0])
    result = agent.invoke(Command(resume={'decisions': [decision]}), config)
    print('--- 최종 결과 ---')
    for m in result['messages']:
        m.pretty_print()

if __name__ == '__main__':
    create_table()
    agent = build_agent(InMemorySaver())
    config = {'configurable':{'thread_id':'aaa'}}
    run(agent, {
                'messages':[{'role':'user', 'content':SAMPLES[0]}]
                }, config)