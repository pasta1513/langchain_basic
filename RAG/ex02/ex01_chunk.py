from langchain_text_splitters import RecursiveCharacterTextSplitter # 긴 글을 작은 조각으로 나누는 도구
from langchain_core.documents import Document # 글과 출처 같은 추가 정보를 함께 저장하는 도구

text = ("일이삼사오육칠팔구십십일십이십삼십사십오십육십칠십팔십구이십.\n\n"
        "제1장 휴가. 연차는 15일이다. 병가는 진단서 제출 시 인정된다.\n\n"
        "제2장 보안. USB 사용은 금지된다.")

print(text)
splitter = RecursiveCharacterTextSplitter(chunk_size=20, chunk_overlap=10) #최대 20자씩 자르고, 앞 뒤 조각 10자
print(splitter) 

chunks = splitter.split_text(text) #chunk로 분할
print("chunk:",len(chunks))
print("chunk:",chunks)

for i, c in enumerate(chunks, 1):
    print(f"{i}:{c}")

docs = [
    Document(
        page_content="일이삼사오육칠팔구십십일십이십삼십사십오십육십칠십팔십구이십",
        metadata={"soruce":"사규","page":2}
    )
]

splitter = RecursiveCharacterTextSplitter(chunk_size=10, chunk_overlap=5)
# chunk_size: 자르는 크기, chunk_overlap: 겹치는 사이즈 

chunks = splitter.split_documents(docs)
print(chunks)

for c in chunks:
    print(f"{c.metadata}|{c.page_content}")

# chunk_size = 한 조각의 최대 크기
# chunk_overlap = 앞뒤 조각이 겹치는 글자 수
# Document = 문서 내용(page_content) + 추가 정보(metadata)
# metadata = 출처, 페이지 번호 등 문서의 부가 정보
# split_text() = 일반 텍스트를 분할
# split_documents() = Document 형태의 문서를 분할 (metadata 유지)