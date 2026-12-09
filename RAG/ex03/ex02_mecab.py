from rank_bm25 import BM25Okapi
from mecab import MeCab

text = '파이썬으로 데이터 분석을 한다.'
m = MeCab()
print(m.morphs(text))

print('--'*60)
print(m.nouns(text))
print(m.pos(text))

# tokens = []
# for w, t in m.pos(text):
#     if 'JK' not in t:
#         print(w, t)
#         tokens.append(w)
tokens = [w for w, t in m.pos(text) if 'JK' not in t and t != 'SF']
print(' '.join(tokens))
print('--'*60)

docs = [
    '파이썬은 배우기 쉬운 프로그래밍 언어이다.',
    '자바는 객체지향 프로그래밍 언어이다.',
    '파이썬은 데이터 분석을 한다.',
    '데이터 분석에는 통계가 중요하다.'
]
for d in docs:
    print(m.morphs(d))
print('--'*60)

bm25 = BM25Okapi([m.morphs(d) for d in docs])
q = '데이터 분석 통계'
q = m.morphs(q)
# print(q)

scores = bm25.get_scores(q)
print(scores)
print('--'*60)

ranked = sorted(zip(scores, docs), reverse=True)
for s, d in ranked:
    print(f'{s:.3f} - {d}')