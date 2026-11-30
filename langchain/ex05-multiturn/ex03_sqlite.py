import sqlite3

from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver

from llm_config import get_llm

config = {'configurable':{'thread_id':'user-2'}}
conn = sqlite3.connect('chat_history.db', check_same_thread=False)
saver = SqliteSaver(conn)

agent = create_agent(
    model=get_llm(),
    checkpointer=saver
)

while True:
    msg = input('입력(exit): ')

    if msg == 'exit':
        break
    elif msg == 'db':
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