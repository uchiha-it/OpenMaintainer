"""Bounded, read-only Python maintenance review. No imports from target projects."""
import ast
import doctest
import json
import keyword
from pathlib import Path
import re
import os

from .report import IGNORED_DIRS, reject_symlink_path

MAX_FILES = 100
MAX_SIZE = 128 * 1024
MAX_TOTAL = 2 * 1024 * 1024
MAX_SYMBOLS = 400
MAX_ENTRIES = 10000
SKIP = IGNORED_DIRS | {"node_modules", "private", "secrets", "env", "vendor",
                       "site-packages", "fixtures", "generated", "credentials"}
MARKERS = {"readme": "readme", "license": "license", "contributing": "contributing",
           "changelog": "changelog", "security": "security"}
IDENT = re.compile(r'[A-Za-z][A-Za-z0-9_]{0,79}')


def inventory():
    return {"schema": "openmaintainer/2.1", "origin": "local", "partial": False,
            "files": 0, "tests": 0, "read": 0, "errors": 0, "symbols": [],
            "markers": dict.fromkeys(MARKERS, False), "changes": [],
            "access": {"source": False, "symbols": False, "examples": False, "subjects": False}}


def eligible(parts):
    if any(p.startswith('.') or p.lower() in SKIP for p in parts):
        return False
    stem = parts[-1].lower().split('.')[0]
    return not re.search(r'(^|[_-])(keys?|credentials?|secrets?|passwords?|tokens?|private|settings|config)([_-]|$)',stem)


def observe(report, parts):
    report["files"] += 1
    name = parts[-1].lower()
    if len(parts) == 1:
        for k in MARKERS:
            if name.split('.')[0] == k:
                report["markers"][k] = True
    is_test = (name.startswith("test_") or any(p.lower() in ("test","tests","__tests__") for p in parts[:-1])
               or re.search(r'(_test|\.test|\.spec)\.(py|js|ts|mjs)$',name))
    if is_test and name.endswith(('.py','.js','.mjs','.ts')):
        report['tests'] += 1
        return False
    return name.endswith('.py')


def literal(node):
    """Only small JSON values may become proposed test examples."""
    if len(list(ast.walk(node))) > 40:
        raise ValueError
    value = ast.literal_eval(node)
    encoded = json.dumps(value,allow_nan=False)
    if len(encoded)>256 or json.loads(encoded)!=value:
        raise ValueError
    def check(v):
        if isinstance(v,(int,float)) and abs(v)>2**53-1:
            raise ValueError
        if isinstance(v,(list,dict)):
            for item in v if isinstance(v,list) else v.values():
                check(item)
    check(value)
    return value


def contracts(fn, doc):
    try:
        items = doctest.DocTestParser().get_examples(doc)
    except (ValueError, RecursionError):
        return []
    out = []
    for e in items[:5]:
        try:
            call = ast.parse(e.source,mode="eval").body
            if not (isinstance(call,ast.Call) and isinstance(call.func,ast.Name)
                    and call.func.id == fn.name and not call.keywords and len(call.args)<=8
                    and not e.options and not e.exc_msg):
                continue
            args = [literal(a) for a in call.args]
            expected = literal(ast.parse(e.want,mode="eval").body)
            out.append([args,expected])
        except (SyntaxError,TypeError,OverflowError,ValueError,RecursionError):
            continue
    return out


def module_name(parts):
    names = list(parts[:-1])+[parts[-1][:-3]]
    if names[-1]=='__init__':
        names.pop()
    if names and len('.'.join(names))<=1024 and all(IDENT.fullmatch(p) and not keyword.iskeyword(p) for p in names):
        return '.'.join(names)
    return ''


def add_python(report,parts,data):
    report['read']+=1
    try:
        tree=ast.parse(data.decode("utf-8-sig"))
    except (SyntaxError,ValueError,UnicodeError,RecursionError,OverflowError):
        report['errors']+=1
        report['partial']=True
        return
    policy=report['access']
    module=module_name(parts) if policy['symbols'] else ''
    for fn in tree.body:
        if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)) or fn.name.startswith('_'):
            continue
        if len(report['symbols'])>=MAX_SYMBOLS:
            report['partial']=True
            break
        doc=ast.get_docstring(fn) or ''
        args=fn.args
        params=args.posonlyargs+args.args
        branches=sum(isinstance(n,(ast.If,ast.IfExp,ast.For,ast.While,ast.ExceptHandler,ast.BoolOp,ast.comprehension))
                     for n in ast.walk(fn))
        name=fn.name if policy['symbols'] and IDENT.fullmatch(fn.name) else ''
        sync=isinstance(fn,ast.FunctionDef)
        cases=contracts(fn,doc) if policy['examples'] and name and module and sync else []
        report['symbols'].append(dict(lang='py',name=name,module=module,
            line=fn.lineno,lines=fn.end_lineno-fn.lineno+1,
            params=len(params)+len(args.kwonlyargs)+int(bool(args.vararg))+int(bool(args.kwarg)),
            documented=bool(doc.strip()),branches=branches,cases=cases,
            callable=bool(name and module and sync),file=report['read']))


def policy(report, source=False, symbols=False, examples=False, subjects=False):
    if (symbols and not source) or (examples and not symbols):
        raise ValueError("Use --source for --symbols and both options for --examples.")
    report['access'].update(source=source,symbols=symbols,examples=examples,subjects=subjects)


def inspect_local(root, *, source=False, symbols=False, examples=False):
    root=Path(root)
    reject_symlink_path(root)
    if not root.is_dir():
        raise ValueError("Choose a stable local project directory.")
    report=inventory()
    policy(report,source,symbols,examples)
    pending=[root]
    budget=MAX_TOTAL
    count=0
    while pending:
        directory=pending.pop()
        try:
            with os.scandir(directory) as entries:
                batch=[]
                for e in entries:
                    count+=1
                    if count>MAX_ENTRIES:
                        report['partial']=True
                        return report
                    batch.append(e)
            for e in sorted(batch,key=lambda e:e.name):
                path=Path(e.path)
                parts=path.relative_to(root).parts
                if not eligible(parts) or e.is_symlink():
                    continue
                if e.is_dir(follow_symlinks=False):
                    if len(parts)<24:
                        pending.append(path)
                    else:
                        report['partial']=True
                    continue
                if not e.is_file(follow_symlinks=False) or not observe(report,parts) or not source:
                    continue
                if report['read']>=MAX_FILES or e.stat(follow_symlinks=False).st_size>min(MAX_SIZE,budget):
                    report['partial']=True
                    continue
                try:
                    reject_symlink_path(path)
                    with path.open('rb') as stream:
                        data=stream.read(min(MAX_SIZE,budget)+1)
                    if len(data)>min(MAX_SIZE,budget):
                        report['partial']=True
                        continue
                    budget-=len(data)
                    add_python(report,parts,data)
                except OSError:
                    report['partial']=True
        except OSError:
            report['partial']=True
    return report
