"""Summarize real Trivy JSON; never interpret a missing scan as zero findings."""
import json
from pathlib import Path
out=['# Trivy findings','', 'Counts are scanner findings, not a guarantee of safety.','']
for name in ['trivy-source.json','trivy-image.json']:
    p=Path('evidence')/name
    if not p.exists():raise SystemExit('Missing required scan: '+str(p))
    d=json.loads(p.read_text());out+=['## '+name,'']
    rows=[]
    for target in d.get('Results',[]):
        for kind in ['Vulnerabilities','Secrets','Misconfigurations']:
            for v in target.get(kind) or []:
                rows.append([v.get('VulnerabilityID',v.get('ID',v.get('RuleID','Unknown'))),v.get('Severity','UNKNOWN'),target.get('Target',''),v.get('PkgName',v.get('Title','')),v.get('FixedVersion',v.get('Resolution','Review scanner recommendation'))])
    out+=['Findings: '+str(len(rows)),'','| ID | Severity | Target | Package or issue | Fix |','|---|---|---|---|---|']
    for row in rows:out.append('| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in row)+' |')
    out.append('')
Path('evidence/vulnerability-findings.md').write_text('\n'.join(out))
print('Created evidence/vulnerability-findings.md from actual scan files.')
