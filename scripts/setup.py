"""Generate local credentials, then optionally start the app. Never print secrets."""
from pathlib import Path
import argparse
import os
import secrets
import subprocess
import sys
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--run',action='store_true');args=p.parse_args()
f=root/'.env'
if not f.exists():
    fd=os.open(f,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,'w') as out:
        out.write('ADMIN_PASSWORD='+secrets.token_urlsafe(32)+'\nPUBLIC_ORIGIN=http://localhost:8000\n')
    print('Created .env. Your administrator password is in that local file. Do not record or commit it.')
if args.run:
    env=os.environ.copy()
    for line in f.read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):
            key,value=line.split('=',1);env[key]=value
    subprocess.run([sys.executable,str(root/'app.py')],env=env,cwd=root,check=True)
else:
    print('Ready. Run docker compose up --build -d, or python scripts/setup.py --run')
