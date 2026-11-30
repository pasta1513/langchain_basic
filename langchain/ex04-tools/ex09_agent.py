from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser

from llm_config import get_llm
from tools import multify

agent = create_agent(
    model=get_llm(),
    tools=[multify],
    system_prompt='간략하게 한 줄로만 답한다.'
)

res = agent.invoke(
    {'messages':[
        {'role':'user', 'content':'3 곱하기 9는?'}
        ]
    }
)

print(res)

for t in res['messages']:
    print(type(t))
    print(t.content)
    print('--'*50)

    