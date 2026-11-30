from pydantic import BaseModel, Field
from langchain.agents import create_agent

from llm_config import get_llm
from tools import multify

class CalcAnswer(BaseModel):
    '''계산 결과'''
    result: int = Field(description='계산 결과 숫자')
    explain: str = Field(description='계산 과정 한 줄 설명')

agent = create_agent(
    model=get_llm(),
    tools=[multify],
    system_prompt='간략하게 한 줄로만 대답한다.',
    response_format=CalcAnswer
)

res = agent.invoke({'messages':[{'role':'user', 'content':'3 곱하기 9 곱하기 2'}]})

for t in res['messages']:
    print(t.content)