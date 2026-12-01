"""Read and verify a working pack without extracting paths or executing content."""
import argparse,hashlib,json,zipfile,sys
from pathlib import PurePosixPath

def verify(path):
    with zipfile.ZipFile(path) as z:
        infos=z.infolist();names=[i.filename for i in infos]
        if len(set(names))!=len(names) or len(names)>151:raise ValueError('Duplicate or excessive entries')
        if sum(i.file_size for i in infos)>22_000_000:raise ValueError('Uncompressed size exceeds bound')
        for n in names:
            q=PurePosixPath(n)
            if q.is_absolute() or '..' in q.parts or '\\' in n:raise ValueError('Unsafe path')
        m=json.loads(z.read('manifest.json'));assert m['format']=='katalyse.local-working-pack/1' and m['canonical_artifact'] is False
        expected={f['path']:f for f in m['files']}
        if len(expected)!=len(m['files']) or set(expected)!=set(names)-{'manifest.json'}:raise ValueError('Manifest does not match file set')
        for n,f in expected.items():
            raw=z.read(n)
            if len(raw)!=f['bytes'] or hashlib.sha256(raw).hexdigest()!=f['sha256']:raise ValueError('Mismatch: '+n)
        return len(expected)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('pack');a=ap.parse_args()
    try:print(f'Integrity verified: {verify(a.pack)} entries. No authority, rights or scientific validity asserted.')
    except Exception as e:print('Invalid pack:',e,file=sys.stderr);sys.exit(1)
