from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

# print(__file__)
BASE_DIR = Path(__file__).resolve().parents[1]
# print(BASE_DIR)

sample_dir = BASE_DIR / 'sample_data/pdf/aws_genai_quiz.pdf'
# print(sample_dir)

loader = PyPDFLoader(sample_dir)
docs = loader.load()
print(type(docs))
print(len(docs))
print(type(docs[0]))
print(docs[0].metadata)
print(docs[0].page_content)