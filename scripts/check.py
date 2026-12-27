"""Offline validation. The two YAML documents use JSON-compatible syntax."""
from pathlib import Path
import json
import re

LISTS = ('company','reject','direct','proxy','ai-exclude','ai')
REGION = r'^[a-z0-9-]+-aiplatform\.googleapis\.com$'
DOMAIN = re.compile(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}')
FILES = ['rules/'+name+'.list' for name in LISTS]+['config/policy.yaml','tests/domains.yaml']

def match(rule,host):
    kind,name = rule.split(',',1)
    if kind=='DOMAIN-REGEX':
        return re.fullmatch(name,host) is not None
    return host==name or (kind=='DOMAIN-SUFFIX' and host.endswith('.'+name))

def validate(files):
    cfg=json.loads(files['config/policy.yaml'])
    if cfg!={'version':2,'geosite':{'ai':['openai','anthropic','google-deepmind']},
             'geoip':{'proxy':['telegram']},'fallback':'DIRECT'}:
        raise ValueError('Unsupported policy')
    result={k:[] for k in LISTS}
    seen={}
    for key in LISTS:
        path='rules/'+key+'.list'
        for num,line in enumerate(files[path].splitlines(),1):
            rule=line.strip()
            if not rule or rule.startswith('#'): continue
            loc=f'{path} line {num}'
            kind,_,name=rule.partition(',')
            if kind=='DOMAIN-REGEX' and name==REGION and key=='ai':
                pass
            elif kind not in ('DOMAIN','DOMAIN-SUFFIX') or not DOMAIN.fullmatch(name) or len(name)>253:
                raise ValueError(loc+' invalid rule')
            if rule in seen:
                raise ValueError(loc+' duplicate/conflict with '+seen[rule])
            if len(seen)>=2000: raise ValueError('Too many rules')
            if key!='ai-exclude':
                for other in LISTS:
                    if other in (key,'ai-exclude'):continue
                    for prev in result[other]:
                        if match(prev,name) or match(rule,prev.split(',',1)[1]):
                            raise ValueError(loc+' overlaps '+seen[prev])
            seen[rule]=loc
            result[key].append(rule)
    cases=json.loads(files['tests/domains.yaml'])
    if not isinstance(cases,list) or not 1<=len(cases)<=300:raise ValueError('Invalid test cases')
    for num,(host,want) in enumerate(cases,1):
        actual=next((k for k in LISTS if any(match(r,host) for r in result[k])),'none')
        if actual!=want:raise ValueError(f'tests/domains.yaml case {num} expected {want}, got {actual}')
    return result

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    lists=validate({p:(root/p).read_text(encoding='utf-8') for p in FILES})
    print('OK', {name:len(items) for name,items in lists.items()})
