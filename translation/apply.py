#!/usr/bin/env python3
"""把译文字典合并进 Localizable.xcstrings，并做严格校验。"""
import json, re, sys, os

XCSTRINGS = 'SideStore/Localizable.xcstrings'
PH = re.compile(r'%(?:\d+\$)?[-+#0]*(?:\d+|\*)?(?:\.\d+)?(?:hh|h|ll|l|q|L|z|t|j)?[@dDfFuUxXoOeEgGcCsSpPaA]|%%')

def placeholders(s):
    return sorted(PH.findall(s))

def load_glossary(path):
    out = {}
    if not os.path.exists(path):
        return out
    # key 可能含真实换行，用 \x00 在 TSV 里占位
    with open(path) as f:
        for line in f:
            line = line.rstrip('\n')
            # 译文中用字面 \n 表示换行（TSV 是单行格式）
            if '\t' in line:
                en, zh = line.split('\t', 1)
                en = en.replace('\\n', '\n')
                zh = zh.replace('\\n', '\n')
                line = en + '\t' + zh
            if not line or line.startswith('#'):
                continue
            if '\t' not in line:
                continue
            en, zh = line.split('\t', 1)
            out[en] = zh
    return out

def main():
    d = json.load(open(XCSTRINGS))
    strings = d['strings']
    gloss = load_glossary('translation/zh.tsv')
    added = 0
    errors = []
    for en, zh in gloss.items():
        if en not in strings:
            errors.append(f'[missing-key] {en!r}')
            continue
        if not zh:
            continue
        if placeholders(en) != placeholders(zh):
            errors.append(f'[placeholder] {en!r} -> {zh!r}  {placeholders(en)} vs {placeholders(zh)}')
            continue
        entry = strings[en]
        locs = entry.setdefault('localizations', {})
        locs['zh-Hans'] = {
            'stringUnit': {'state': 'translated', 'value': zh}
        }
        added += 1
    json.dump(d, open(XCSTRINGS, 'w'), ensure_ascii=False, indent=2, sort_keys=True)
    # 统计
    total = len(strings)
    done = sum(1 for v in strings.values() if 'zh-Hans' in v.get('localizations', {}))
    print(f'本次写入: {added}')
    print(f'zh-Hans 覆盖: {done}/{total} ({done*100//total}%)')
    if errors:
        print(f'\n错误 {len(errors)} 条:')
        for e in errors[:40]:
            print('  ', e)
        sys.exit(1)
    print('校验通过')

if __name__ == '__main__':
    main()
