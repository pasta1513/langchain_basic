from langchain_core.documents import Document

docs = [
    Document(
        page_content='연차는 15일',
        metadata={'source':'취업규칙', 'category':'인사'},
    ),
    Document(
        page_content='식대 지원',
        metadata={'source':'복리후생 안내', 'category':'복지'}
    ),
    Document(
        page_content='USB 사용 금지',
        metadata={'source':'정보보안 규정', 'category':'보안'}
    ),
    Document(
        page_content='헬스장 할인',
        metadata={'source':'복리후생 안내', 'category':'복지'}
    ),
    Document(
        page_content='육아휴직 가능',
        metadata={'source':'취업규칙', 'category':'인사'}
    ),
]

dic_list = {}
for d in docs:
    category = d.metadata['category']

    if category not in dic_list:
        dic_list[category] = []

    dic_list[category].append(d.page_content)
    print(f'[{d.metadata['source']}/{d.metadata['category']}] {d.page_content}')
print()
for key, value in dic_list.items():
    print(f'--- {key} ({len(value)}건) ---')

    for v in value:
        print(v)