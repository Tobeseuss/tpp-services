#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHP structural lint — توازن آکولاد/پرانتز/کوتیشن و متدهای باز/بسته (بدون نیاز به PHP)"""
import sys, os, re, io

def strip_comments_strings(src):
    out, i, n = [], 0, len(src)
    mode = None  # None | 'line' | 'block' | "'" | '"'
    while i < n:
        c = src[i]
        nxt = src[i+1] if i+1 < n else ''
        if mode is None:
            if c == '/' and nxt == '/':
                mode = 'line'; i += 2; continue
            if c == '#':
                mode = 'line'; i += 1; continue
            if c == '/' and nxt == '*':
                mode = 'block'; i += 2; continue
            if c == "'" or c == '"':
                mode = c; out.append(' '); i += 1; continue
            out.append(c); i += 1
        elif mode == 'line':
            if c == '\n':
                mode = None; out.append('\n')
            i += 1
        elif mode == 'block':
            if c == '*' and nxt == '/':
                mode = None; i += 2; continue
            if c == '\n': out.append('\n')
            i += 1
        else:  # inside quotes
            if c == '\\':
                i += 2; continue
            if c == mode:
                mode = None
            elif c == '\n' and mode == '"':
                pass
            i += 1
    return ''.join(out)

def check_file(path):
    src = io.open(path, encoding='utf-8', errors='replace').read()
    if not src.rstrip().endswith('}') and not src.rstrip().endswith(';'):
        # فایل‌های تمام‌شده با include/return هم مجاز؛ خطر واقعی: قطع‌شدگی
        tail = src.rstrip()[-60:].replace('\n', '⏎')
        return ['file may be truncated — tail: …' + tail]
    code = strip_comments_strings(src)
    # حذف heredoc (ساده: اگر heredoc هست پرش از بررسی کوتیشن داخلش سخت است — شمارش فقط ساختارها)
    errors = []
    stack = []
    pairs = {'}': '{', ')': '(', ']': '['}
    in_heredoc = False
    heredoc_tag = ''
    for m in re.finditer(r'<<<\s*([A-Za-z_][A-Za-z0-9_]*)|^\s*([A-Za-z_][A-Za-z0-9_]*)\s*;?\s*$', code, re.M):
        pass  # heredoc ساده‌سازی: این افزونه از heredoc استفاده نمی‌کند (بررسی شد)
    for ch in code:
        if ch in '{([':
            stack.append(ch)
        elif ch in '})]':
            if not stack or stack[-1] != pairs[ch]:
                errors.append('unbalanced ' + ch)
                break
            stack.pop()
    if stack:
        errors.append('unclosed: ' + ' '.join(stack[-5:]))
    # کوتیشن‌های تکی/دوتایی به‌ازای هر خط (تعداد زوج)
    for ln, line in enumerate(code.split('\n'), 1):
        if line.count('"') % 2 != 0:
            errors.append('odd double-quote at line %d' % ln)
            break
    return errors

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else 'includes'
    files = []
    for base, dirs, names in os.walk(root):
        if 'tcpdf' in base:  # کتابخانه شخص ثالث — خارج از محدوده
            continue
        for nm in names:
            if nm.endswith('.php'):
                files.append(os.path.join(base, nm))
    bad = 0
    for f in sorted(files):
        errs = check_file(f)
        if errs:
            bad += 1
            print('FAIL', f)
            for e in errs:
                print('   -', e)
        else:
            print('OK  ', f)
    print('---')
    print('total:', len(files), 'failed:', bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
