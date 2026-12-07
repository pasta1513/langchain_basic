import os
from langchain_community.document_loaders import CSVLoader, DirectoryLoader
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sample_dir = BASE_DIR / 'sample_data'

loader = DirectoryLoader(
    path=sample_dir,
    glob='**/*.csv',
    loader_cls=CSVLoader,
    loader_kwargs={
        'encoding':'utf-8-sig',
        'content_columns':['title', 'user_question', 'answer'],
        'metadata_columns':['doc_id', 'category', 'priority', 'product_type']
    }
)
docs = loader.load()
print(f'총 Document 수: {len(docs)}')
print('--- page_content[0] ---')
print(docs[0].page_content)
print('--- metadata[0] ---')
print(docs[1].metadata)
print('--- 가져온 파일 이름 ---')
sources = {os.path.basename(d.metadata['source']) for d in docs}    # set으로 중복 제
for s in sorted(sources):
    print(s)