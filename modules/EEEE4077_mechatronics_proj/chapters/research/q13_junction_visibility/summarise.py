#!/usr/bin/env python3
"""Q13 results table from the probe logs (logs/*.txt). Prints Markdown.

Skips logs whose controls failed (stray hits > 0) or that aborted; lists them at the end.
Run: python3 summarise.py
"""
import glob
import os
import re
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))


def parse(path):
    text = open(path).read()
    head = re.search(r'spawn=\(([-\d.]+), .*?square_side=([\d.]+)', text)
    if not head or 'ABORT' in text:
        return None
    ctrl = re.search(r'stray person hits \(> [\d.]+ m from GT\) (\d+); scans with GT in lane but no hit (\d+)', text)
    gt = re.search(r'median \|along\| ([\d.]+) m, median \|across\| ([\d.]+) m', text)
    warn = [float(w) for w in re.findall(r'warning=([\d.]+) s', text)]
    along = [float(a) for a in re.findall(r'mean along-error this crossing=([-+\d.]+) ?m', text)]
    return dict(file=os.path.basename(path), x=float(head[1]), sq=float(head[2]),
                stray=int(ctrl[1]), blind=int(ctrl[2]), med_along=float(gt[1]), med_across=float(gt[2]),
                warn=warn, along=along, not_seen=text.count('NOT SEEN'))


def main():
    runs, bad = [], []
    for p in sorted(glob.glob(os.path.join(HERE, 'logs', '*.txt'))):
        if 'controls_failed' in p:
            bad.append(os.path.basename(p))
            continue
        r = parse(p)
        (runs.append(r) if r and r['stray'] == 0 and r['blind'] == 0 else bad.append(os.path.basename(p)))
    runs.sort(key=lambda r: (r['x'], -r['sq'], r['file']))
    print('| Parked x | Square | Crossings | Warning median (range), s | GT median abs along / across, m '
          '| Mean along-error per crossing, m | Log |')
    print('|---|---|---|---|---|---|---|')
    for r in runs:
        w = r['warn']
        print(f"| {r['x']:.0f} | {r['sq']} | {len(w)} (not seen {r['not_seen']}) | "
              f"{st.median(w):.2f} ({min(w):.2f}–{max(w):.2f}) | {r['med_along']:.3f} / {r['med_across']:.3f} | "
              f"{', '.join(f'{a:+.2f}' for a in r['along'])} | [{r['file']}](logs/{r['file']}) |")
    print(f'\nExcluded (controls failed or aborted): {", ".join(bad) if bad else "none"}')


if __name__ == '__main__':
    main()
