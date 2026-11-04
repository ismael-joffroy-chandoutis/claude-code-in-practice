#!/usr/bin/env python3
# Extrait les MÉTADONNÉES des journaux Claude Code (jamais le texte des messages).
# Sortie : un fichier par session (JSON lignes) avec horodatages, modèle, tokens, noms d'outils, sous-agent oui/non.
# Usage : nice -n 19 python3 extract.py <dossier projects> <sortie.jsonl> [processus]
import sys, os, json, hashlib, multiprocessing as mp

KEEP = ('"type":"assistant"', '"type":"user"', '"type": "assistant"', '"type": "user"')

def h(s):
    return hashlib.sha1(s.encode()).hexdigest()[:12]

def one(path):
    ev = []
    proj = os.path.basename(os.path.dirname(path))
    try:
        with open(path, 'rb') as f:
            for raw in f:
                if len(raw) > 2_000_000:
                    continue
                head = raw[:400].decode('utf-8', 'ignore')
                if not any(k in head for k in KEEP) and b'"type":"assistant"' not in raw[:4000] and b'"type":"user"' not in raw[:4000]:
                    continue
                try:
                    o = json.loads(raw)
                except Exception:
                    continue
                t = o.get('type')
                if t not in ('assistant', 'user'):
                    continue
                m = o.get('message') or {}
                e = {'t': o.get('timestamp', ''), 'k': t[0], 'sc': bool(o.get('isSidechain')),
                     'v': o.get('version', ''), 'ep': o.get('entrypoint', '')}
                c = m.get('content')
                if t == 'assistant':
                    e['m'] = m.get('model', '')
                    u = m.get('usage') or {}
                    e['u'] = [u.get('input_tokens', 0) or 0, u.get('output_tokens', 0) or 0,
                              u.get('cache_creation_input_tokens', 0) or 0, u.get('cache_read_input_tokens', 0) or 0]
                    if isinstance(c, list):
                        tools = [b.get('name', '') for b in c if isinstance(b, dict) and b.get('type') == 'tool_use']
                        if tools:
                            e['tl'] = tools
                    if o.get('isApiErrorMessage'):
                        e['err'] = o.get('apiErrorStatus') or 1
                else:
                    if isinstance(c, list):
                        tr = [b for b in c if isinstance(b, dict) and b.get('type') == 'tool_result']
                        if tr:
                            e['tr'] = len(tr)
                            e['te'] = sum(1 for b in tr if b.get('is_error'))
                        else:
                            e['human'] = 1
                    elif isinstance(c, str):
                        e['human'] = 1
                    e['pm'] = o.get('permissionMode', '')
                ev.append(e)
    except Exception as x:
        return {'proj': proj, 'sid': h(path), 'error': str(x)[:80], 'ev': []}
    return {'proj': proj, 'sid': h(path), 'size': os.path.getsize(path), 'ev': ev}

def main():
    root, out = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    files = []
    for d, _, fs in os.walk(root):
        files += [os.path.join(d, x) for x in fs if x.endswith('.jsonl')]
    done = 0
    with open(out, 'w') as w, mp.Pool(n) as p:
        for r in p.imap_unordered(one, files, chunksize=8):
            w.write(json.dumps(r, separators=(',', ':')) + '\n')
            done += 1
            if done % 1000 == 0:
                print(f'{done}/{len(files)}', flush=True)
    print(f'fini {done}/{len(files)}')

if __name__ == '__main__':
    main()
