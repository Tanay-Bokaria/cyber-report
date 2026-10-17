import os,secrets
fd=os.open('.env.ci',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as f:f.write('ADMIN_PASSWORD='+secrets.token_urlsafe(32)+'\nPUBLIC_ORIGIN=http://localhost:8000\n')
