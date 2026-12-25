#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ابزار عمومی انتشار GitHub Release برای Tobeseuss/tpp-services
مثال:
  python3 github_release.py --tag v1.20.0 --sha 90c0d3e... \
      --notes notes.md --asset /path/a.zip --asset /path/b.zip --latest false
توکن از argv خوانده می‌شود و فقط در حافظه می‌ماند.
"""
import json, sys, os, argparse, subprocess, urllib.request, urllib.error

REPO = 'Tobeseuss/tpp-services'
API = 'https://api.github.com'

def api(method, url, token, data=None, raw=None, ctype='application/json'):
    req = urllib.request.Request(url, method=method)
    req.add_header('Authorization', 'Bearer ' + token)
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('X-GitHub-Api-Version', '2022-11-28')
    req.add_header('User-Agent', 'tpp-release-bot')
    body = None
    if raw is not None:
        body = raw
        req.add_header('Content-Type', ctype)
    elif data is not None:
        body = json.dumps(data).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, body) as r:
            txt = r.read().decode('utf-8')
            return r.status, (json.loads(txt) if txt else {})
    except urllib.error.HTTPError as e:
        txt = e.read().decode('utf-8', 'replace')
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {'raw': txt[:400]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--token', required=True)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--sha', default=None, help='کامیت هدف تگ (پیش‌فرض: main فعلی)')
    ap.add_argument('--name', default=None, help='عنوان Release (پیش‌فرض: TPP Services <tag>)')
    ap.add_argument('--notes', required=True, help='فایل markdown یادداشت انتشار')
    ap.add_argument('--asset', action='append', required=True, help='فایل پیوست (تکرارشدنی)')
    ap.add_argument('--latest', default='true', choices=['true', 'false'])
    ap.add_argument('--repo-path', default=None, help='مسیر ریپو لوکال — اگر داده شود، main ابتدا خودکار push می‌شود')
    a = ap.parse_args()
    token = a.token.strip()

    st, me = api('GET', API + '/user', token)
    if st != 200:
        print('TOKEN INVALID:', st); return 1
    print('OK auth as:', me.get('login'))

    # قاعده طلایی پروژه: پیش از Release، main لوکال باید push شده باشد
    if a.repo_path:
        p = subprocess.run(['git', '-C', a.repo_path, 'rev-parse', 'main'],
                           capture_output=True, text=True)
        local_sha = p.stdout.strip()
        st2, c2 = api('GET', API + '/repos/%s/commits/main' % REPO, token)
        remote_sha = c2.get('sha') if st2 == 200 else None
        if local_sha and remote_sha and local_sha != remote_sha:
            print('-> remote main (%s) != local (%s) — pushing first ...'
                  % (remote_sha[:12], local_sha[:12]))
            url = 'https://x-access-token:%s@github.com/%s.git' % (token, REPO)
            pr = subprocess.run(['git', '-C', a.repo_path, 'push', url, 'main'],
                                capture_output=True, text=True)
            print((pr.stdout + pr.stderr)[-500:])
            if pr.returncode != 0:
                print('ERR: push failed'); return 1

    # کنترل تکراری نبودن release
    st, ex = api('GET', API + '/repos/%s/releases/tags/%s' % (REPO, a.tag), token)
    if st == 200:
        print('ERR: release %s already exists: %s' % (a.tag, ex.get('html_url'))); return 1

    notes = open(a.notes, encoding='utf-8').read()
    payload = {
        'tag_name': a.tag,
        'name': a.name or ('TPP Services %s' % a.tag),
        'body': notes,
        'draft': False,
        'prerelease': False,
        'make_latest': a.latest,
    }
    if a.sha:
        # درس ۱.۲۴.۰ — target_commitish باید SHA کامل ۴۰ کاراکتری باشد؛ SHA کوتاه 422 می‌دهد.
        # اگر کوتاه بود، از ریپوی لوکال به کامل تبدیل کن.
        if len(a.sha) < 40:
            if not a.repo_path:
                print('ERR: short --sha needs --repo-path to resolve full SHA'); return 1
            fr = subprocess.run(['git', '-C', a.repo_path, 'rev-parse', a.sha],
                                capture_output=True, text=True)
            if fr.returncode != 0:
                print('ERR: cannot resolve short sha:', fr.stderr[-200:]); return 1
            a.sha = fr.stdout.strip()
            print('-> resolved sha to', a.sha)
        payload['target_commitish'] = a.sha
    st, rel = api('POST', API + '/repos/%s/releases' % REPO, token, data=payload)
    if st not in (200, 201):
        print('ERR create release:', st, rel); return 1
    print('OK release created:', rel.get('html_url'))

    up = rel['upload_url'].split('{')[0]
    ok = True
    for path in a.asset:
        name = os.path.basename(path)
        st2, res = api('POST', up + '?name=' + name, token,
                       raw=open(path, 'rb').read(), ctype='application/zip')
        if st2 not in (200, 201):
            print('ERR upload asset', name, st2, res); ok = False
        else:
            print('OK asset:', res.get('name'), res.get('size'), 'bytes, state:', res.get('state'))

    st, fin = api('GET', API + '/repos/%s/releases/%d' % (REPO, rel['id']), token)
    print('FINAL:', fin.get('html_url'))
    for x in fin.get('assets', []):
        print('  asset:', x.get('name'), x.get('size'), x.get('state'))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
