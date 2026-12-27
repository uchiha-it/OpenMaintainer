"""Rebuild the local release from an explicit publish list. Never uploads."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import zipapp

ROOT=Path(__file__).resolve().parents[1]
VERSION='3.0.1'
SOURCE='OpenMaintainer-'+VERSION
BUNDLE=SOURCE+'-portable'


def checksums(items):
    return ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(items))


def archive(out, name, root, files):
    with zipfile.ZipFile(out/(name+'.zip'),'x',zipfile.ZIP_DEFLATED) as z:
        for filename in sorted(files):
            z.write(root/filename,name+'/'+filename)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path,help='New empty local distribution directory')
    args=parser.parse_args()
    out=args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error('Choose an empty destination.')
    out.mkdir(parents=True,exist_ok=True)
    files=(ROOT/'scripts/publish.txt').read_text(encoding='utf8').splitlines()
    for name in files:
        p=ROOT/name
        if not p.is_file() or p.is_symlink() or p.resolve()!=p.absolute() or not p.resolve().is_relative_to(ROOT):
            raise ValueError("Expected a regular distribution file.")
        if re.search(r'(^|/)(\.env|private|__pycache__|\.git/)|\.(pem|key|pfx)$',name,re.I):
            raise ValueError('Unexpected release path.')
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp)
        src=tmp/'src'
        for name in files:
            (src/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,src/name)
        subprocess.run([sys.executable,'ui/build.py'],cwd=src,check=True)
        for name in ['openmaintainer/OpenMaintainer.html','OpenMaintainer.html']:
            if (src/name).read_bytes()!=(ROOT/name).read_bytes():
                raise ValueError('Run python ui/build.py before packaging.')
        archive(out,SOURCE,src,files)
        build=tmp/'portable'
        build.mkdir()
        subprocess.run([sys.executable,'-m','pip','wheel','--no-index','--no-build-isolation','--no-deps','-w',str(build),'.'],cwd=src,check=True)
        wheel=build/('openmaintainer-'+VERSION+'-py3-none-any.whl')
        with zipfile.ZipFile(wheel) as w:
            for name in ['OpenMaintainer.html','model.json','ACORN-LICENSE.txt','studio.py']:
                if 'openmaintainer/'+name not in w.namelist():
                    raise ValueError('Incomplete wheel.')
        app=tmp/'app'
        for name in files:
            if name.startswith('openmaintainer/'):
                (app/name).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(src/name,app/name)
        shutil.copyfile(src/'LICENSE',app/'LICENSE')
        (app/'__main__.py').write_text('from openmaintainer.cli import main\nraise SystemExit(main())\n',encoding='utf8')
        zipapp.create_archive(app,build/'OpenMaintainer.pyz',compressed=True)
        for name in ['OpenMaintainer.html','LICENSE','STUDIO.md','SECURITY.md','RELEASE.md','VALIDATION.md','START.md','ui/vendor/ACORN-LICENSE.txt']:
            shutil.copyfile(src/name,build/Path(name).name)
        shutil.copytree(src/'examples',build/'examples')
        (build/'SHA256SUMS.txt').write_text(checksums(p for p in build.iterdir() if p.is_file()),encoding='utf8')
        archive(out,BUNDLE,build,[p.relative_to(build).as_posix() for p in build.rglob('*') if p.is_file()])
        shutil.copyfile(build/'OpenMaintainer.html',out/(SOURCE+'.html'))
        (out/'SHA256SUMS.txt').write_text(checksums(out.iterdir()),encoding='utf8')


if __name__=='__main__':
    main()
