"""Export reviewed four-language Odii themes from complete local JSONL snapshots."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from odii import clean_text, write_json, IngestionError, SOURCE

ROOT=Path(__file__).resolve().parents[2]
LANGS={'ko':'ko','en':'en','jp':'ja','cn1':'zh-CN'}

def records(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def build(cache, reviewed, output, manifest):
    mapping=json.loads(reviewed.read_text())
    themes, stories={},{}
    stats=Counter()
    for lang in LANGS:
        for theme in records(cache/f'themeBasedList-{lang}.jsonl'):
            key=tuple(str(theme.get(k,'')) for k in ('langCode','tid','tlid'))
            if key[0]!=lang or not all(x.isdigit() for x in key[1:]) or key in themes:
                raise IngestionError('Invalid or duplicate theme-language tuple')
            themes[key]=theme
        for story in records(cache/f'storyBasedList-{lang}.jsonl'):
            key=tuple(str(story.get(k,'')) for k in ('langCode','tid','tlid','stid','stlid'))
            if key[0]!=lang or not all(x.isdigit() for x in key[1:]) or key in stories:
                raise IngestionError('Invalid or duplicate exact story tuple')
            if key[:3] not in themes:
                stats['unmatchedTheme']+=1
                continue
            stories[key]=story
    documents={}
    # Preserve existing safe collections, including languages not updated this cycle.
    for p in output.glob('*.json'):
        d=json.loads(p.read_text())
        if d.get('source')!=SOURCE: raise IngestionError('Unexpected story source')
        if not re.fullmatch(r'[a-z0-9-]+',d.get('siteId','')) or d.get('lang') not in LANGS.values() or p.stem!=d['siteId']+'-'+d['lang']:
            raise IngestionError('Invalid existing document identity')
        for story in d['stories']:
            clean_text(story['title']);clean_text(story['text'])
        documents[p.stem]=d
    for site,binding in mapping.items():
        if not re.fullmatch(r'[a-z0-9-]+',site) or not binding['tids'] or any(not str(t).isdigit() for t in binding['tids']):
            raise IngestionError('Invalid reviewed site binding')
        for lang,public in LANGS.items():
            name=site+'-'+public
            accepted={str(s['stlid']):s for s in documents.get(name,{}).get('stories',[])}
            for key,story in sorted(stories.items()):
                if key[0]!=lang or key[1] not in binding['tids']: continue
                script=story.get('script')
                if key[:4]==('en','233','650','969') and isinstance(script,str):
                    script=script.replace('<The Good Old Seongsanpo Sea>','〈The Good Old Seongsanpo Sea〉')
                try:
                    text=clean_text(script)
                    title=clean_text(story.get('storyTitle') or story.get('title'))
                except IngestionError:
                    stats['omittedUnsafeOrMissing']+=1
                    continue
                candidate=dict(zip(('lang','tid','tlid','stid','stlid'),(public,*key[1:])),title=title,text=text)
                if key[4] in accepted:
                    if accepted[key[4]]['stid']!=key[3]: raise IngestionError('Conflicting story-language identity')
                    stats['deduplicatedOrUpdated']+=1
                accepted[key[4]]=candidate
            if accepted:
                documents[name]={'siteId':site,'lang':public,'association':'theme','source':SOURCE,'stories':list(accepted.values())}
    index={}
    for name,d in sorted(documents.items()):
        index.setdefault(d['siteId'],{})[d['lang']]=len(d['stories'])
    # All validation precedes publication. No file removals or point-binding changes.
    for name,d in sorted(documents.items()): write_json(output/(name+'.json'),d)
    write_json(manifest,index)
    stats.update({'sites':len(index),'documents':len(documents)})
    for lang in LANGS.values():stats[lang]=sum(x.get(lang,0) for x in index.values())
    return dict(stats)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',required=True,type=Path)
    p.add_argument('--reviewed',type=Path,default=Path(__file__).with_name('odii-national-reviewed.json'))
    p.add_argument('--output',type=Path,default=ROOT/'public/destination-stories')
    p.add_argument('--manifest',type=Path,default=ROOT/'src/pages/place/odii-site-stories.json')
    a=p.parse_args()
    print(json.dumps(build(a.cache,a.reviewed,a.output,a.manifest)))
