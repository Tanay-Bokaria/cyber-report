"""Export existing AWS CLI temporary credentials privately for Jenkins Secret file."""
import argparse,json,os,subprocess
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('--profile',default='default');args=parser.parse_args()
result=subprocess.run(['aws','configure','export-credentials','--profile',args.profile,'--format','process'],check=True,capture_output=True,text=True)
c=json.loads(result.stdout);path=Path.home()/'.threatdesk-jenkins-credentials'
fd=os.open(path,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
with os.fdopen(fd,'w') as out:
 out.write('[default]\naws_access_key_id='+c['AccessKeyId']+'\naws_secret_access_key='+c['SecretAccessKey']+'\n')
 if c.get('SessionToken'):out.write('aws_session_token='+c['SessionToken']+'\n')
print('Saved credentials privately to '+str(path)+'. Add as Jenkins Secret file aws-credentials; delete this export after use. Refresh when the session expires.')
