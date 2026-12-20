from docx import Document
import re,json,os,zipfile
src='/mnt/data/physiology_source/Тесты_физиология_с_ответами.docx'
out='/mnt/data/physiology_quiz_full'
doc=Document(src)
sections={1:'Физиология возбудимых тканей',2:'Физиология центральной нервной системы'}
questions=[]; section=0; cur=None; pending=False
for idx,p in enumerate(doc.paragraphs):
    t=p.text.strip()
    if re.search(r'ФИЗИОЛОГИЯ ВОЗБУДИМЫХ ТКАНЕЙ',t,re.I): section=1; continue
    if re.search(r'ФИЗИОЛОГИЯ ЦЕНТРАЛЬНОЙ НЕРВНОЙ СИСТЕМЫ',t,re.I): section=2; continue
    m=re.match(r'^(\d+)\.\s+(.+)',t)
    if m and section:
        if cur: questions.append(cur)
        cur={'id':f'{section}-{int(m.group(1))}','section':section,'number':int(m.group(1)),'question':m.group(2).strip(),'options':[]}
        pending=False; continue
    if not cur: continue
    if t=='☑': pending=True; continue
    if t.startswith(('☐','☑')):
        cur['options'].append({'text':re.sub(r'^[☐☑]\s*','',t).strip(),'correct':t.startswith('☑') or pending})
        pending=False
    elif t and cur['options'] and pending:
        cur['options'][-1]['text'] += ' '+t; pending=False
    elif t and cur['options'] and not re.match(r'^Стр\.',t):
        cur['options'][-1]['text'] += ' '+t
if cur: questions.append(cur)
# Validate sequence and answer key before exporting
for s in (1,2):
    part=[q for q in questions if q['section']==s]
    assert [q['number'] for q in part]==list(range(1,len(part)+1)), (s,len(part))
    for q in part:
        assert len(q['options'])>=2, q
        assert sum(o['correct'] for o in q['options'])==1, q
        assert all(o['text'] for o in q['options']), q
assert len(questions)==370
with open(out+'/questions.json','w',encoding='utf-8') as f:
    json.dump({'sections':sections,'total':len(questions),'questions':questions},f,ensure_ascii=False,indent=2)
