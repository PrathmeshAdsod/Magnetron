"""Versioned offline ranking. Scores are retrieval evidence, never entailment."""
from collections import Counter
import hashlib
import math
from pathlib import Path
import re
import unicodedata
from .artifacts import canonical,digest

VERSION='bounded-hybrid-lexical-v2'
ENGINE=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
LIMITS={'max_chunks':6000,'max_source_chars':200000,'max_chunk_chars':800,'overlap':100,'per_source':3}


def tokens(text):
    return re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',text).casefold(),re.UNICODE)[:100000]


def chunk_document(text,sections=None):
    if not isinstance(text,str) or not 20<=len(text)<=LIMITS['max_source_chars']:raise ValueError('Outside bounded source text envelope')
    sections=sections or [{'id':'text','kind':'text','start':0,'end':len(text)}]
    result=[]
    for section in sections:
        a,b=section['start'],section['end']
        if type(a) is not int or type(b) is not int or not 0<=a<=b<=len(text):raise ValueError('Invalid normalized section offsets')
        for start in range(a,b,700):
            end=min(start+800,b)
            result.append({'ordinal':len(result),'start':start,'end':end,'text':text[start:end],
                'locator':{k:v for k,v in section.items() if k not in {'start','end','text'}}})
    return result


def make_index(documents,policy):
    indexed=[]
    for source,document in documents:
        for chunk in document['chunks']:
            indexed.append({**chunk,'source_id':source.id,'source_title':source.title,'source_digest':source.digest,
                'chunk_id':source.id+':'+str(chunk['ordinal']),'kind':source.kind,'citations':document.get('citations',[]),
                'need_keys':source.attributes['need_keys']})
    if len(indexed)>LIMITS['max_chunks']:raise ValueError('Retrieval corpus ceiling reached; narrow the reviewed source scope')
    return {'schema':VERSION,'engine_digest':ENGINE,'policy':policy,'chunks':indexed,'index_digest':digest(indexed),
        'authority':'retrieval_not_entailment','local_inference':False}


def rank(index,need_key,query):
    candidates=[c for c in index['chunks'] if need_key in c['need_keys']]
    if not candidates:return []
    query_words=tokens(query);original=set(query_words)
    expanded=set(original)
    for group in index['policy'].get('aliases',[]):
        variants=[tokens(v) for v in group]
        if any(set(v)<=original for v in variants):
            expanded.update(t for variant in variants for t in variant)
    counts=[Counter(tokens(c['text'])) for c in candidates]
    lengths=[sum(c.values()) for c in counts];average=max(1,sum(lengths)/len(lengths))
    df=Counter(t for count in counts for t in count)
    phrase=' '.join(query_words)
    ranked=[]
    for chunk,count,length in zip(candidates,counts,lengths):
        bm25=sum(math.log(1+(len(counts)-df[t]+.5)/(df[t]+.5))*count[t]*2.2/(count[t]+1.2*(.25+.75*length/average))*(1 if t in original else .45)
            for t in expanded if t in count)
        normalized=' '.join(tokens(chunk['text']))
        exact_phrase=bool(len(query_words)>1 and phrase in normalized)
        # Identifier matching only. Ordinary prose fragments cannot gain a score
        # from accidental character overlap with a different factual statement.
        identifiers=[w for w in query_words if any(c.isdigit() for c in w) and len(w)>=4]
        char_score=0
        for identifier in identifiers:
            grams={identifier[i:i+3] for i in range(len(identifier)-2)}
            for word in count:
                other={word[i:i+3] for i in range(max(0,len(word)-2))}
                similarity=len(grams&other)/max(1,len(grams|other))
                if similarity>=.7:char_score=max(char_score,similarity*.3)
        score=bm25+int(exact_phrase)*1.5+char_score
        if score>0:
            ranked.append({**{k:v for k,v in chunk.items() if k!='need_keys'},'score':round(score,6),
                'rank_evidence':{'matched_terms':sorted(original&set(count))[:24],'alias_terms':sorted((expanded-original)&set(count))[:24],
                    'exact_phrase':exact_phrase,'identifier_similarity':round(char_score,6)},'semantic_support':'not_established'})
    return sorted(ranked,key=lambda c:(-c['score'],c['source_id'],c['ordinal']))


def select_chunks(candidates,top_k,budget):
    selected=[];per_source=Counter()
    for chunk in candidates:
        if len(selected)>=top_k:break
        if per_source[chunk['source_id']]>=LIMITS['per_source']:continue
        if any(c['source_id']==chunk['source_id'] and max(0,min(c['end'],chunk['end'])-max(c['start'],chunk['start']))>.5*min(c['end']-c['start'],chunk['end']-chunk['start']) for c in selected):continue
        if len(canonical([*selected,chunk]).decode())>budget:continue
        selected.append(chunk);per_source[chunk['source_id']]+=1
    return selected
