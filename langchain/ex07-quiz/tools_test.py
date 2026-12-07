from datetime import date
from langchain.tools import tool
from sqlalchemy.orm import Session

from db_test import MinutesTable, SessionLocal
from schemas_test import Minutes, MinutesRead

def add_minutes(minutes: Minutes, db: Session):
    print('--- add minutes ---')
    data = minutes.model_dump(mode='json')  # 3. 다시 json으로 문자열 변환해서 db에 저장
    print(data)

    minuteTable = MinutesTable(**data) # **: 딕셔너리를 unpacking해서 각각의 키값을 전달
    db.add(minuteTable)
    db.commit()
    db.refresh(minuteTable)
    return MinutesRead.model_validate(minuteTable)

@tool(args_schema=Minutes)
def save_minutes(**kwargs): # 1. 딕셔너리 타입으로 받고
    '''
        회의 메모를 정리한 내용을 회의록 DB에 새로 저장한다.
    '''
    print('--- save tool ---')
    print(kwargs)
    # print(Minutes.model_validate(kwargs))
    with SessionLocal() as db:
        result = add_minutes(Minutes.model_validate(kwargs), db) # 2. Minutes 객체로 변환해서
    return f'저장 완료 (id={result.id})'

def get_minutes_one(minutes_id: int, db: Session):
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    return MinutesRead.model_validate(row)

@tool
def get_minutes(minutes_id: int):
    '''
        회의록 번호(minutes_id)로 회의록 하나의 전체 내용을 조회한다.
    '''
    with SessionLocal() as db:
        result = get_minutes_one(minutes_id, db)
    if not result:
        return f'{minutes_id}번 회의록은 존재하지 않습니다.'
    return result.model_dump_json()

if __name__ == '__main__':
    row = Minutes(
        title = '연습 회의',
        meeting_date = date(2026, 12, 3),
        attendees = ['박부장', '송대리'],
        summary = '오늘의 회의 요약',
        decisions = ['회의에서 정해진 것', '장애 원인은 로그 분석으로 함'],
        action_items = [{'owner':'김부장', 'task':'로그 분석', 'due':'2026-12-10'}]
    )
    # result = save_minutes.invoke(row)
    # print(f'저장 완료 (id={result})')
    print(get_minutes.invoke({'minutes_id':11}))

TOOLS = [save_minutes, get_minutes]