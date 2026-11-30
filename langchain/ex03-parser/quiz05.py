import base64

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pathlib import Path
from pydantic import BaseModel, Field

from llm_config import get_llm

class BusinessCard(BaseModel):
    company: str = Field(description='회사명')
    name: str = Field(description='이름')
    phone: str = Field(description='전화번호')
    email: str = Field(description='이메일')
    address: str = Field(description='주소')

folder_dir = Path(__file__).parent / 'card'

llm = get_llm()
prompt = ChatPromptTemplate.from_messages([
    ('system', "이미지에서 정보를 추출한다. 확실하지 않은 정보는 꾸며내지 않고 '확인 불가'로 표시한다."),
    ('human', [
        {'type':'text', 'text':'{msg}'},
        {'type':'image', 'base64':'{b64}', 'mime_type':'{type}'}
    ])
])

chain = prompt | llm.with_structured_output(BusinessCard)

# p.name    # '홍길동.jpg'  → 파일 이름 전체
# p.stem    # '홍길동'      → 확장자를 뺀 이름
# p.suffix  # '.jpg'        → 확장자만
# p.parent  # Path('card') → 파일이 들어 있는 폴더
name = input('[질문] ')
matches = [p for p in folder_dir.glob(f'{name}.*')
           if p.suffix.lower() in ('.png', '.jpg', '.jpeg')]
if not matches:
    print('해당하는 사람의 명함을 찾을 수 없습니다.')
    exit()
img_dir = matches[0]
img_b64 = base64.b64encode(img_dir.read_bytes()).decode('utf-8')
mime = {'.png':'image/png', '.jpg':'image/jpeg', '.jpeg':'image/jpeg'}[img_dir.suffix.lower()]

info = chain.invoke({'msg':'이 사진에서 정보를 추출해.', 'b64':img_b64, 'type':mime})
# print(info.model_dump())

key_mapping = {
    'company': '상호',
    'name': '이름',
    'phone': '전화',
    'email': '이메일',
    'address': '주소'
}
card_read = '\n'.join(f'{key_mapping[key]}: {value}'
                      for key, value in info.model_dump().items())
print(card_read)