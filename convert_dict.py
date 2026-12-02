# -*- coding: utf-8 -*-
"""
将 ECDICT 的 ecdict.csv 转换为紧凑的离线词典 dict.json
格式: { "word": ["音标", "中文释义"], ... }
仅保留常见词（按词频 frq/bnc 与 Collins 星级过滤），并展开不规则词形。
"""
import csv, json, re, os

SRC = '.dicttmp/package/assets/ecdict.csv'
OUT = 'dict.json'

FRQ_MAX = 50000   # 当代语料库词频排名上限（越小越常见）
BNC_MAX = 50000   # BNC 词频排名上限
MAX_TRANS = 240   # 释义最大字符数

LEARNER_TAGS = ('zk', 'gk', 'cet4', 'cet6', 'ky', 'ielts', 'toefl', 'gre')

WORD_RE = re.compile(r"^[a-z][a-z'\-.]*$")

# 与 app.js 的 lookup() 保持一致的后缀还原规则（用于判断是否为规则词形）
SUFFIX_RULES = [
    (re.compile(r'ies$'), 'y'),
    (re.compile(r'es$'), ''),
    (re.compile(r's$'), ''),
    (re.compile(r'ied$'), 'y'),
    (re.compile(r'ed$'), ''),
    (re.compile(r'ing$'), ''),
    (re.compile(r'ingly$'), ''),
    (re.compile(r'ly$'), ''),
    (re.compile(r'er$'), ''),
    (re.compile(r'est$'), ''),
]


def reduce_form(w):
    if w.endswith("n't"):
        w = w[:-3] + 'n'
    if w.endswith("'re"):
        w = w[:-3]
    if w.endswith("'s"):
        w = w[:-2]
    for rx, rep in SUFFIX_RULES:
        c = rx.sub(rep, w)
        if c != w:
            return c
    return w


def is_regular(base, form):
    return reduce_form(form) == base


def norm_phonetic(p):
    if not p:
        return ''
    p = p.strip().replace('ә', 'ə')  # 西里尔 schwa -> IPA schwa
    return p


def norm_trans(t):
    if not t:
        return ''
    # 处理字面量 \n \r \t（ECDICT 在字段里存的是转义文本）以及真实换行
    t = t.replace('\\r', ' ').replace('\\t', ' ').replace('\\n', '\n')
    t = t.replace('\r', ' ').replace('\t', ' ')
    t = re.sub(r'\n{2,}', '\n', t)
    t = re.sub(r'[ \t]+', ' ', t).strip(' \n')
    if len(t) > MAX_TRANS:
        t = t[:MAX_TRANS].rstrip() + '…'
    return t


def main():
    entries = {}
    inflections = {}   # 词形 -> 原形

    with open(SRC, encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 11:
                continue
            word, phonetic, _def, translation, _pos, collins, _oxford, tag, bnc, frq, exchange = row[:11]
            word = (word or '').strip()
            if not word:
                continue
            w = word.lower()
            if not WORD_RE.match(w):
                continue

            # 反向映射：任何词形都可以通过 0:原形 指回基础词（如 went -> 0:go）
            if exchange:
                for part in exchange.split('/'):
                    if part.startswith('0:'):
                        base = part[2:].strip().lower()
                        if re.match(r'^[a-z]+$', base):
                            inflections.setdefault(w, base)

            translation = norm_trans(translation)
            if not translation:
                continue

            def _i(x):
                return int(x) if (x or '').strip().isdigit() else 0

            def _has_learner_tag(t):
                if not t:
                    return False
                return any(x in t.split() for x in LEARNER_TAGS)

            keep = (0 < _i(frq) <= FRQ_MAX) or (0 < _i(bnc) <= BNC_MAX) or _i(collins) >= 1 or _has_learner_tag(tag)
            if not keep:
                continue

            p = norm_phonetic(phonetic)
            if w not in entries:
                entries[w] = [p, translation]

            # 正向映射：基础词 -> 不规则词形（go -> p:went/d:gone/i:going/3:goes）
            if exchange:
                for part in exchange.split('/'):
                    if ':' not in part:
                        continue
                    k, v = part.split(':', 1)
                    v = v.strip().lower()
                    if k in ('p', 'd', 'i', '3', 's', 'r', 't') and re.match(r'^[a-z]+$', v):
                        if not is_regular(w, v):  # 只收录规则还原搞不定的词形
                            if v not in entries and v not in inflections:
                                inflections[v] = w

    # 展开：仅当原形在词典中时才补入词形
    added = 0
    for form, base in inflections.items():
        if base in entries and form not in entries:
            entries[form] = entries[base]
            added += 1

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, separators=(',', ':'))

    size = os.path.getsize(OUT)
    print(f'base entries: {len(entries) - added}')
    print(f'inflected forms added: {added}')
    print(f'total: {len(entries)}')
    print(f'size: {size/1024/1024:.2f} MB')


if __name__ == '__main__':
    main()
