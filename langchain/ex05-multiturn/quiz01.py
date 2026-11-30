import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware

from llm_config import get_llm

user = input('사용자 id 입력: ')
config = {'configurable':{'thread_id':user}}
conn = sqlite3.connect('quiz01_history.db', check_same_thread=False)
saver = SqliteSaver(conn)

agent = create_agent(
    model=get_llm(),
    checkpointer=saver
)

while True:
    msg = input('입력(1 - 요약 확인, exit - 종료): ')

    if msg == 'exit':
        break
    elif msg == '1':
        msgs = agent.get_state(config).values.get('messages', [])
        
        for msg in msgs:
            print('--'*50)
            print(f'{type(msg).__name__}: {msg.content}')
        
        print('=='*50)
        continue

    res = agent.invoke({'messages':
                        [{'role':'user', 'content':msg}]
                        }, config)

    print(res['messages'][-1].content)
    print('=='*50)

conn.close()