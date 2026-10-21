import os

raw_path = 'evidence/lcov.raw'
info_path = 'evidence/lcov.info'

if os.path.exists(raw_path):
    with open(raw_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    records = content.split('end_of_record')
    clean_records = []
    for r in records:
        if 'app.js' in r:
            lines = []
            for l in r.strip().splitlines():
                if l.startswith('SF:'):
                    lines.append('SF:web/app.js')
                elif l.startswith(('TN:', 'FN:', 'FNDA:', 'FNF:', 'FNH:', 'BRDA:', 'BRF:', 'BRH:', 'DA:', 'LH:', 'LF:')):
                    lines.append(l)
            if lines:
                clean_records.append('\n'.join(lines) + '\nend_of_record\n')
    with open(info_path, 'w', encoding='utf-8') as out_f:
        out_f.write(''.join(clean_records))
    print(f'Generated {info_path} with {len(clean_records)} record(s).')
else:
    print(f'{raw_path} not found.')
