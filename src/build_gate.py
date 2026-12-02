#!/usr/bin/env python3
"""
build_gate.py — the validator as a build gate (atu-method decision m73, 2026-12-02: block).

A chapter whose validate_chapter findings exceed its dated waiver is NOT written: its JSON
and HTML keep their previous version, and the run exits nonzero.

Waivers live in data/validator-waivers.json, per chapter and per category, e.g.
    {"acts/7": {"AUGMENT_MISSING": 2}}
A chapter passes when, for every category, its count of findings is at most the waived count.
The file was seeded 2026-12-02 from the findings on that day's build (165 of 260 chapters had
some), so the gate starts green and blocks only new or extra findings. A waiver is lowered,
never raised, by editing the file. Raising one is a deliberate act with its own date and reason.

Usage:
    python src/build_gate.py --check             # report every chapter in build/ against waivers
    python src/build_gate.py --seed              # (re)write waivers from build/ today
    python src/build_gate.py --calibrate         # both poles; refuses to report if they fail
"""
import argparse
import copy
import datetime
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import validate_chapter as V  # noqa: E402

_REPO_ROOT = os.path.dirname(_HERE)
WAIVERS = os.path.join(_REPO_ROOT, 'data', 'validator-waivers.json')


class GateFailure(Exception):
    pass


def findings(output):
    """Per-category finding counts for one chapter's generated output (input is not mutated)."""
    data = copy.deepcopy(output)
    cur = None
    ch = data.get('chapter', '?')
    for e in data.get('data', []):
        if 'v' in e:
            cur = e['v']
        else:
            e['ref'] = f'{ch}:{cur}'
    rep = V.validate(data)
    return {cat: len(items) for cat, items in rep.findings.items()}, rep


def load_waivers(path=WAIVERS):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        return json.load(f).get('chapters', {})


def excess(found, waived):
    """Categories whose count is above the waiver: {cat: (found, waived)}."""
    return {c: (n, waived.get(c, 0)) for c, n in found.items() if n > waived.get(c, 0)}


def check(book, chapter, output, waivers=None):
    """Raise GateFailure if this chapter's findings exceed its waiver."""
    waivers = load_waivers() if waivers is None else waivers
    found, rep = findings(output)
    over = excess(found, waivers.get(f'{book}/{chapter}', {}))
    if over:
        lines = [f'{book}/{chapter} blocked by the validator gate (m73):']
        for c, (n, w) in sorted(over.items()):
            lines.append(f'  {c}: {n} found, {w} waived')
            for ref, form, detail in rep.findings[c][:3]:
                lines.append(f'    {ref} {form} {detail}')
        raise GateFailure('\n'.join(lines))


def calibrate():
    """Known-bad must block, known-good must pass; uses a real built chapter."""
    sample = os.path.join(_REPO_ROOT, 'build', 'mark', '1.json')
    with open(sample, encoding='utf-8') as f:
        good = json.load(f)
    base, _ = findings(good)
    waiv = {'mark/1': dict(base)}
    check('mark', 1, good, waiv)  # must pass: at its own waiver
    bad = copy.deepcopy(good)
    for e in bad['data']:
        if e.get('segs'):
            e['segs'] = [{'t': 'ΧΧΧ'}] + e['segs']  # segs no longer concatenate to the surface
            break
    try:
        check('mark', 1, bad, waiv)
    except GateFailure:
        pass
    else:
        raise AssertionError('calibration: a broken chapter was not blocked')
    assert excess({'A': 2}, {'A': 2}) == {} and excess({'A': 3}, {'A': 2}) == {'A': (3, 2)}
    assert excess({'B': 1}, {}) == {'B': (1, 0)}
    return True


def _built_chapters():
    for book in sorted(os.listdir(os.path.join(_REPO_ROOT, 'build'))):
        d = os.path.join(_REPO_ROOT, 'build', book)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith('.json') and fn[:-5].isdigit():
                yield book, int(fn[:-5]), os.path.join(d, fn)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--seed', action='store_true')
    g.add_argument('--calibrate', action='store_true')
    a = ap.parse_args()
    calibrate()
    if a.calibrate:
        print('calibration passed: broken chapter blocked, chapter at its waiver passes')
        return
    if a.seed:
        chapters = {}
        for book, ch, path in _built_chapters():
            with open(path, encoding='utf-8') as f:
                found, _ = findings(json.load(f))
            if found:
                chapters[f'{book}/{ch}'] = found
        doc = {'_dated': datetime.date.today().isoformat(),
               '_why': 'm73 build gate baseline: findings on this date are waived; new or extra findings block. '
                       'Lower a count when a finding is fixed; never raise one without a date and reason.',
               'chapters': dict(sorted(chapters.items()))}
        with open(WAIVERS, 'w', encoding='utf-8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print(f'seeded {len(chapters)} chapter waivers -> {WAIVERS}')
        return
    waivers = load_waivers()
    bad = n = 0
    for book, ch, path in _built_chapters():
        n += 1
        with open(path, encoding='utf-8') as f:
            try:
                check(book, ch, json.load(f), waivers)
            except GateFailure as e:
                bad += 1
                print(e)
    print(f'{n} chapters checked, {bad} over their waiver')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
