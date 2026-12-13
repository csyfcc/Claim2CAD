import json,os,glob,collections,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
B='/mnt/egar_disk/EGAR_Journal_20261130'
F=B+'/journal_multiround_v1/attr_online_20261202_v1/factorial'
A=B+'/journal_multiround_v1/attr_online_20261202_v1'
qa=json.load(open(B+'/v2/EGAR/data/frozen459_gold_derived_needs_scope_clarified_v3.json',encoding='utf-8'))
Q={str(r.get('id') or r.get('qa_id')):r for r in qa}
CC=B+'/v2/EGAR/data/stru_data/compiled_structured_batch5_reference_reviewed/child_chunks'
TXT={}
def walk(o):
    if isinstance(o,dict):
        cid=o.get('chunk_id') or o.get('id'); body=o.get('text') or o.get('content') or o.get('chunk_text')
        if isinstance(cid,str) and '_C_' in cid and isinstance(body,str) and len(body)>20: TXT[cid]=body
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
for fp in glob.glob(os.path.join(CC,'*.json')):
    try: walk(json.load(open(fp,encoding='utf-8')))
    except Exception: pass
lens=sorted(len(v) for v in TXT.values())
print('段落长度 中位=%d 均值=%d p90=%d p99=%d max=%d 总=%d'%(
    lens[len(lens)//2],sum(lens)//len(lens),lens[int(len(lens)*0.9)],lens[int(len(lens)*0.99)],lens[-1],len(lens)),flush=True)
def rows(p):
    d=collections.defaultdict(dict)
    for l in open(p,encoding='utf-8'):
        if l.strip():
            r=json.loads(l); d[str(r['qa_id'])][r['method']]=r
    return d
ids=sorted(set(x.strip() for x in open(F+'/baseline_120/subset120.txt',encoding='utf-8') if x.strip()))
key=open(os.path.expanduser('~/.cf_api_key')).read().strip()
URL='https://cf.api.fan/v1/chat/completions'
SYS='你是专利技术证据审核员。只依据给定证据段落判断，不得引入外部知识。'
TPL=('问题：{q}\n\n待核验的结论：{a}\n\n证据段落（系统提交的 5 段完整原文）：\n{ev}\n\n'
     '判断：仅凭上述证据段落，该结论是否被充分支持？\n'
     '严格要求：只能输出「支持」或「不支持」两个词之一。若证据只是部分相关、只能间接说明、或需要外部常识补充，一律输出「不支持」。')
def call(x):
    _,q,a,ev=x
    body=json.dumps({'model':'deepseek-flash','temperature':0,'max_tokens':4096,'messages':[
        {'role':'system','content':SYS},{'role':'user','content':TPL.format(q=q,a=a,ev=ev)}]},ensure_ascii=False).encode()
    for k in range(4):
        try:
            req=urllib.request.Request(URL,data=body,headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
            with urllib.request.urlopen(req,timeout=180) as r:
                t=json.loads(r.read())['choices'][0]['message']['content']
            if '不支持' in t: return '不支持'
            if '支持' in t: return '支持'
            return 'ERR'
        except Exception:
            time.sleep(2+k*2)
    return 'ERR'
def pack(p,m):
    d=rows(p); out=[]
    for q in ids:
        r=d.get(q,{}).get(m); qq=Q.get(q)
        if not r or not qq or not qq.get('answer'): continue
        ev='\n'.join('[%d] %s'%(i,(TXT.get(cid,'')[:3000] or '(未取到)')) for i,cid in enumerate((r.get('ranked_chunk_ids') or [])[:5],1))
        out.append((q,qq['question'],qq['answer'],ev))
    return out
arms=[('Initial',F+'/same_subset120/policy_results.jsonl','InitialOnly'),
      ('EGAR',F+'/same_subset120/policy_results.jsonl','EGAR-Rule'),
      ('IRCoT',F+'/baseline_120/policy_results.jsonl','IRCoT'),
      ('S2G-RAG',F+'/baseline_120/policy_results.jsonl','S2G-RAG'),
      ('SetR',F+'/baseline_120/policy_results.jsonl','SetR')]
res={}; allv={}
for name,p,m in arms:
    P=pack(p,m); t0=time.time()
    with ThreadPoolExecutor(max_workers=6) as ex: vs=list(ex.map(call,P))
    c=collections.Counter(vs)
    valid=len(vs)-c['ERR']
    res[name]=dict(n=len(vs),support=c['支持'],no=c['不支持'],err=c['ERR'],
                   rate=c['支持']/valid if valid else 0)
    allv[name]=dict(zip([x[0] for x in P],vs))
    print('%-9s n=%d 支持=%d 不支持=%d ERR=%d 支持率=%.4f %.0fs'%(
        name,len(vs),c['支持'],c['不支持'],c['ERR'],res[name]['rate'],time.time()-t0),flush=True)
    json.dump({'strict_fulltext':res},open(A+'/artifacts/design_face_v2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
def ok(v): return v=='支持'
print('--- 配对（EGAR 相对对方，好/差/同）---',flush=True)
for nm in ['Initial','IRCoT','S2G-RAG','SetR']:
    o=allv.get(nm,{}); a=allv.get('EGAR',{})
    qs=[q for q in a if q in o and a[q]!='ERR' and o[q]!='ERR']
    w=sum(1 for q in qs if ok(a[q]) and not ok(o[q])); l=sum(1 for q in qs if ok(o[q]) and not ok(a[q]))
    print('EGAR vs %-8s %d / %d  同=%d  n=%d'%(nm,w,l,len(qs)-w-l,len(qs)),flush=True)
print('DONE')
