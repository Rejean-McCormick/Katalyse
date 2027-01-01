"""kOA-Diag native entry point. Never uses the operator's database or public search."""
import os,sys,subprocess,tempfile,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='katalyse-native-') as d:
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(('KATALYSE_','PYTHON'))}
    env.update(PYTHONPATH=str(root/'backend'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',
               KATALYSE_DATABASE_URL='sqlite:///'+(Path(d)/'test.sqlite').as_posix(),
               KATALYSE_MODE='disabled',KATALYSE_ALLOW_PUBLIC_SEARCH='0')
    proc=subprocess.run([sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider','tests'],cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
    print(proc.stdout);print(proc.stderr)
    if proc.returncode:raise SystemExit(proc.returncode)
    if not re.search(r'\b[1-9]\d* passed\b',proc.stdout) or re.search(r'\b[1-9]\d* (?:skipped|failed|errors?|xfailed|xpassed)\b',proc.stdout):raise SystemExit(1)
    print('KATALYSE_NATIVE_PASS: isolated owner tests; no cross-owner qualification')
