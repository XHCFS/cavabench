"""Format supplementary rows from the archived measurements, without rerunning simulations."""
import csv
import re
from pathlib import Path
import numpy as np
from common import FLOOR, boot, gap, table
from supplement.fair05 import counts, share


def cells(r):
    for folder in ('look_corrected', 'choice_corrected'):
        root = r / folder
        for f in sorted(row[0] for row in table(root / 'r_N20.tsv')):
            dataset = 'dandi001565' if f.startswith('sub-') else f.partition('_')[0].replace('z', 'zenodo').replace('d0', 'dandi0')
            name = f if f.startswith('sub-') else f.partition('_')[2]
            yield [rf'\citep{{{dataset}}}', name.replace('_', r'\_'),
                   *((counts(root, f, t, 'A2') or (0,))[0] for t in ('s2p','cm'))]


def overlap_tuning(r, tuning):
    for label, name in tuning:
        pairs = [[counts(r / 'choice_corrected', name, tool, m) for m in ('A2','B2')] for tool in ('s2p','cm')]
        for threshold in (.8, .5):
            row = [label if threshold == .8 else r'\quad overlap 0.5']
            for pair in pairs:
                row.append(', '.join(str(c[0] if c else 0) for c in pair) if threshold == .8 else '')
                for metric in ('matched','new'):
                    row.append(', '.join(f'{share(c, metric, threshold):.2f}' if c else '--' for c in pair))
            yield row


def half(r, number):
    for tag in ('test_N20','test_N10','test_anscombe','test_half-noise-steps','test_x265',
                'test_x265-anscombe','validation_N20','validation_N40','validation_N80'):
        codec = tag.partition('_')[2]
        name = {'anscombe':'Anscombe codec','half-noise-steps':'Steps of half the noise',
                'x265':'x265 on the values','x265-anscombe':'x265 on the transform'}.get(codec, f'Second store, {codec[1:]} times')
        rows = table(r / 'overlap' / (tag + '.tsv'))
        out = [name]
        for tool in ('s2p','cm'):
            for metric in ('matched','new'):
                d = np.array([gap(m, *map(float, v)) for _, t, m, *v in rows if (t,m)==(tool,metric)])
                mid, low, high = boot(d[np.isfinite(d)])
                out.append(f'{number(mid)} ({number(low)} to {number(high)})' + '*' * int(low < FLOOR[metric]))
        yield out


def repeated(r, labels):
    parts = (r / 'supplement/null.txt').read_text().split('\n== ')[1:]
    cols = [re.search(r'one pair undefined, counts as 0 +all nine +(\d+) of (\d+).*\n +each alone +(.*)', p).groups() for p in parts]
    for i, label in labels:
        yield [*label, *(f'{float(v.split()[i]):.2f}' for _, _, v in cols)]
    yield ['All nine', '', *(f'{n} of {int(k):,}' for n,k,_ in cols)]


def detector(r, labels, number):
    parts = (r / 'supplement/c119.log').read_text().split('\n== ')[1:3]
    cols = [re.findall(r'^  \w+ +\w+ +\d+ files (\S+) \[(\S+), (\S+)\]', p, re.M) for p in parts]
    for i, label in labels:
        row = list(label)
        for col in cols:
            mid, low, high = (number(float(x)) for x in col[i])
            row.append(f'{mid} [{low}, {high}]')
        yield row


def recordings(benchmark):
    with open(benchmark / 'recordings.tsv') as src:
        for x in csv.DictReader(src, delimiter='\t'):
            yield [s.replace('_',r'\_') for s in (x['half'],x['name'],x['dataset'],x['series'] or x['path'],
                                                 x['plane'] or '--',x['every'],x['frames'])]


def layouts(r):
    # The lab audit lists the values of the historic screen in printing order.
    with open(r / 'provenance/check_journal_supplementary.tsv') as src:
        audit = list(csv.DictReader(src, delimiter='\t'))
    for line in (68,69,70,71,72,73,75):
        v = [x['printed'] for x in audit if int(x['line']) == line]
        if line == 75:
            yield ['Second recording, bar','','','',*(r'$\geq$ '+x for x in v)]
            continue
        def block():
            side = v.pop(0) + r'$\times$' + v.pop(0)
            return side + ' split' * (line == 71)
        layout = block() + ' / ' + ('none' if line == 68 else block())
        if line == 72:
            yield [layout, '-- / ' + v[0], 'n.r.', v[1], 'n.r.', 'n.r.', 'n.r.', v[2]]
        else:
            yield [layout, ' / '.join(v[:2]), *v[2:]]
