from langchain_core.tools import tool
from datetime import datetime

@tool
def get_weather(city: str) -> str:
    '''입력된 도시의 현재 날씨를 반환한다.'''
    print('---=== get_weather 호출 ===---')
    return {'서울':'맑음 12도', '부산':'흐림 5도'}.get(city, '정보 없음')

@tool
def multify(a: int, b: int) -> int:
    '''두 정수 a와 b를 곱한 값을 반환한다. 곱셈 계산이 필요할 때 사용한다.'''
    return a * b

@tool
def now() -> str:
    '''현재 시각을 HH:MM 형식으로 반환한다. 지금이 몇 시인지 물을 때 사용한다.'''
    return datetime.now().strftime('%H:%M')