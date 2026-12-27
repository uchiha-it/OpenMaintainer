"""Opt-in anonymous GitHub REST reader for public repositories."""
import base64
import json
import re
from urllib.request import build_opener, HTTPRedirectHandler, Request
from .studio import (MAX_FILES, MAX_TOTAL, MAX_SIZE, MAX_ENTRIES, add_python,
                     eligible, inventory, observe, policy)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def get_json(path):
    req=Request('https://api.github.com/repos/'+path,
                headers={'Accept':'application/vnd.github+json','User-Agent':'OpenMaintainer-2.1'},
                method='GET')
    try:
        with build_opener(NoRedirect).open(req,timeout=12) as response:
            data=response.read(4*1024*1024+1)
        if len(data)>4*1024*1024:
            raise ValueError
        return json.loads(data)
    except (OSError,ValueError,RecursionError) as exc:
        raise ValueError("Public GitHub read failed. Check network, rate limits and repository visibility.") from exc


def public_project(repo, *, source=False, symbols=False, examples=False, subjects=False, fetch=get_json):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}',repo):
        raise ValueError("Expected owner/repository for a public GitHub project.")
    result=inventory()
    result['origin']='github'
    policy(result,source,symbols,examples,subjects)
    def sha(v):
        if not re.fullmatch('[a-f0-9]{40}',v):
            raise ValueError
        return v
    try:
        meta=fetch(repo)
        if meta['private'] is not False:
            raise ValueError
        head=fetch(repo+'/commits/HEAD')
        revision=sha(head['sha'])
        tree=sha(head['commit']['tree']['sha'])
        items=fetch(repo+'/git/trees/'+tree+'?recursive=1')
        result['partial']=bool(items['truncated'] or len(items['tree'])>MAX_ENTRIES)
        remaining=MAX_TOTAL
        for item in items['tree'][:MAX_ENTRIES]:
            parts=item['path'].split('/')
            if item.get('mode') not in ('100644','100755') or not eligible(parts):
                continue
            if not observe(result,parts) or not source:
                continue
            if result['read']>=min(12,MAX_FILES) or item['size']>min(MAX_SIZE,remaining):
                result['partial']=True
                continue
            blob=fetch(repo+'/git/blobs/'+sha(item['sha']))
            if blob.get('encoding')!='base64':
                raise ValueError
            data=base64.b64decode(blob['content'])
            if len(data)!=item['size']:
                raise ValueError
            remaining-=len(data)
            add_python(result,parts,data)
        if subjects:
            history=fetch(repo+'/commits?sha='+revision+'&per_page=50')
            result['changes']=[c['commit']['message'].split('\n')[0][:180] for c in history[:50]]
    except (KeyError,TypeError,AttributeError,IndexError,ValueError) as exc:
        raise ValueError("Unable to read public project. Check owner, repository, rate limit and connection.") from exc
    return result
