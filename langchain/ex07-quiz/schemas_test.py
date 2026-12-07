import copy

from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime

from db_test import MinutesTable, SessionLocal

class ActionItem(BaseModel):
    owner: str = Field(description="담당자 이름. 메모에 없으면 '미정'")
    task:str = Field(description='해야 할 일')
    due: date | None = Field(None, description='마감일 YYYY-MM-DD. 없으면 null')

class Minutes(BaseModel):
    title:str = Field(description='회의 종류. 예:주간회의, 고객사 미팅, 회고')
    meeting_date:date = Field(description='회의 날짜 YYYY-MM-DD. 연도가 없으면 올해')
    attendees:list[str] = Field(description="참석자 이름 목록. '전원'이면 ['팀원 전원']")
    summary:str = Field(description='회의 내용 한 문장 요약')
    decisions:list[str] = Field(description='확정된 결정 사항 목록')
    action_items:list[ActionItem] = Field(description='담다자별 할 일 목록')

class MinutesRead(Minutes):
    id: int
    create_at: datetime

    # model_config: BaseModel이 데이터를 검증하고 변환하는 과정에서 적용할 규칙
    model_config = ConfigDict(from_attributes=True)

class ActionItemUpdate(BaseModel):
    id: int
    owner: str
    task:str
    due: date | None

db = SessionLocal()
def save_minutes_to_db(minutes: Minutes):
    print('--- save ---')
    # print(minutes)
    data = minutes.model_dump(mode='json')      # 날짜까지 전부 json화
    # data['meeting_date'] = minutes.meeting_date # json화되어 문자열이 된 날짜를 다시 date 객체로 저장
    print(data)

    save_data = MinutesTable(**data)
    print('--- db 저장 전 save_data ---')
    print(save_data)
    print(save_data.id)     # db에 저장되기 전이기 때문에 id가 자동 부여되지 않음!

    db.add(save_data)
    db.commit()
    db.refresh(save_data)
    print('--- db 저장 후 save_data ---')
    print(save_data.id)

def update_action_item_to_db(update: ActionItemUpdate):
    print('--- update ---')
    row = db.get(MinutesTable, update.id)
    # row = db.query(MinutesTable) \
    #             .filter(MinutesTable.title == '연습 회의').first()
    # print(row.action_items)
    items = copy.deepcopy(row.action_items)
    targets = [a for a in items if a['owner'] == update.owner]
    # print(targets)
    # print(update)
    changes = update.model_dump(mode='json', exclude={'id'})
    print(changes)
    print('--- 변경 전 targets ---')
    print(targets)

    for a in targets:
        a.update(changes)
    print('--- 변경 후 targets ---')
    print(targets)

    row.action_items = targets
    db.commit()
    db.refresh(row)
    print('--- 수정 후 db 확인 ---')
    print(row.action_items)

def delete_minute_to_db(id: int):
    row = db.get(MinutesTable, id)
    db.delete(row)
    db.commit()

if __name__ == '__main__':
    row = Minutes(
        title = '연습 회의',
        meeting_date = date(2026, 12, 2),
        attendees = ['김부장', '송대리'],
        summary = '오늘의 회의 요약',
        decisions = ['회의에서 정해진 것', '장애 원인은 로그 분석으로 함'],
        action_items = [{'owner':'김부장', 'task':'로그 분석', 'due':'2026-12-10'}]
    )
    # print(row)
    # save_minutes_to_db(row)

    print('--- 목록에서 첫 번째 행 불러오기 ---')
    same = db.query(MinutesTable) \
                .filter(MinutesTable.title == '연습 회의').first()
    print(type(same))
    same_read = MinutesRead.model_validate(same)
    print(type(same_read))
    print(same_read)

    print('--- 모든 목록 확인 ---')
    all_rows = db.query(MinutesTable).all()
    read_rows = [MinutesRead.model_validate(r) for r in all_rows]   # 데이터를 Pydantic 모델로 변환하고 검증해서 배열로 재정의
    print(type(read_rows), len(read_rows))
    print(type(read_rows[0]))
    print(read_rows[0])

    update = ActionItemUpdate(
        id=8, owner='김부장', due='2027-01-01', task='로그분석-22'
    )
    update_action_item_to_db(update)

    delete_minute_to_db(10)