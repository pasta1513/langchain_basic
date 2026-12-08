import os
import pandas as pd

from pathlib import Path
from langchain_core.documents import Document
from langchain_aws import BedrockEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

BASE_DIR = Path(__file__).parents[1] / 'sample_data/csv'
csv_file = sorted(BASE_DIR.glob('*.csv'))

df_list = []
for csv in csv_file:
    df_list.append(pd.read_csv(csv, encoding='utf-8-sig').assign(source=csv.name))
df = pd.concat(df_list, ignore_index=True)
df = df.drop_duplicates(subset='doc_id', ignore_index=True)

docs = [
    Document(
        page_content=f'{d.pop('user_question')}\n{d.pop('answer')}',
        metadata={k: d[k] for k in ['doc_id', 'category', 'priority', 'product_type', 'title', 'source']}
    )
    for d in df.to_dict('records')
]

emb = BedrockEmbeddings(
    model_id=os.getenv('BEDROCK_EMBEDDING_ID'),
    credentials_profile_name='my-bedrock'
)
splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)
chunks = splitter.split_documents(docs)
vs = FAISS.from_documents(chunks, emb)

vs.save_local('faiss_index', index_name='quiz06')

# 확인
q = '실손보험은 어떤 치료비를 보장하나요?'
results = vs.similarity_search_with_score(q, k = vs.index.ntotal)
for doc, score in results[:3]:
    print(f'{score:.3f} | {doc.metadata['doc_id']}({doc.metadata['category']})\n{doc.page_content}\n')