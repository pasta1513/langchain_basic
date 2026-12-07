import copy
from datetime import date, datetime
from sqlalchemy import JSON, Date, DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = 'mysql+pymysql://root:rootroot@localhost:3306/langchain'
engine = create_engine(
    DATABASE_URL, echo=False
)

class Base(DeclarativeBase):
    pass

class Minutes(Base):
    __tablename__ = 'minutes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    meeting_date: Mapped[date] = mapped_column(Date)
    attendees: Mapped[list] = mapped_column(JSON)
    summary: Mapped[str] = mapped_column(Text)
    decisions: Mapped[list] = mapped_column(JSON)
    action_items: Mapped[list] = mapped_column(JSON)
    create_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now())

MinutesTable = Minutes
SessionLocal = sessionmaker(autoflush=False, bind=engine)

def create_table():
    Base.metadata.create_all(bind=engine)

if __name__ == '__main__':
    create_table()
    print('--- 테이블 확인 ---')
    print(list(Base.metadata.tables.keys()))

    db = SessionLocal()
    try:
        row = MinutesTable(
            title = '연습 회의',
            meeting_date = date(2026, 12, 2),
            attendees = ['김부장', '송대리'],
            summary = '오늘의 회의 요약',
            decisions = ['회의에서 정해진 것', '장애 원인은 로그 분석으로 함'],
            action_items = [{'owner':'김부장', 'task':'로그 분석', 'due':None}]
        )
        # print('저장 전 id 확인: ', row.id)
        # db.add(row)
        # db.commit()
        # db.refresh(row)
        # print('저장 후 id 확인: ', row.id)

        all_rows = db.query(MinutesTable).all()
        print('--- 목록 불러오기 ---')
        print(len(all_rows), type(all_rows), type(all_rows[0]))

        found = db.query(MinutesTable).all()[0]
        print(found)
        print(found.title)

        same = db.query(MinutesTable) \
                    .filter(MinutesTable.title == found.title).all()[0]
        print(same.summary)

        same.title = '연습 회의(수정)'
        same.summary = '수정 연습'
        db.commit()
        db.refresh(same)
        print(f'수정 후 확인 - 제목: {same.title}, 내용: {same.summary}')

        found2 = db.query(MinutesTable).all()[1]
        print('--- 수정 전 데이터 확인 ---')
        print(found2.attendees)
        print(found2.action_items)

        found2.attendees[0] = '김김김'
        found2.action_items[0]['due'] = '2026-12-3'
        db.commit()
        db.refresh(found2)
        print('--- 수정 후 데이터 확인 ---') # 리스트 형식이기 때문에 하나만 골라서 변경 x
        print(found2.attendees)
        print(found2.action_items)

        found2.attendees = ['홍길동', '김철수']
        db.commit()
        db.refresh(found2)
        print('--- 진짜 수정 후 데이터 확인 ---')
        print(found2.attendees)
        print(found2.action_items)

        # attendees = copy.copy(found2.attendees)
        # action_items = copy.copy(found2.action_items)
        # attendees[0] = '홍길동'     # 문자열은 immutable이기 때문에 기존 문자열 자체를 수정하는 것도 불가능
        # action_items[0]['due'] = '2026-12-12'   # 얕은 복사기 때문에 원본도 함께 변경
        # print(f'원본 데이터: {found2.attendees}, {found2.action_items}')
        # print(f'얕은 복사본 데이터: {attendees}, {action_items}')
        # print('--'*50)

        # attendees2 = copy.deepcopy(found2.attendees)
        # action_items2 = copy.deepcopy(found2.action_items)
        # attendees2[0] = '홍길동'
        # action_items2[0]['due'] = '2026-12-4'
        # print(f'원본 데이터: {found2.attendees}, {found2.action_items}')
        # print(f'깊은 복사본 데이터: {attendees2}, {action_items2}')

        # db.query(MinutesTable).delete() # 나머지를 포함한 전체 행 삭제
        count = db.delete(same)
        db.commit()
        print(f'삭제 개수: {count}')

    except:
        pass
    finally:
        db.close()