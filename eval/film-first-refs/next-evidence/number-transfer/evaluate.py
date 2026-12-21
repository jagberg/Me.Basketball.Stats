"""Score frozen, familiar review sets after prediction."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from train import STORE, checked, models, np, transfer, combined, digits

BASE = ('449a15f62f211222aa49e0eca3ca81fbba4c230f018eee372db6e621a0b28a36',
        '5d558a1e879ffec0fa4348d2b83fe66028b92420cd1fa02cca485eaf4fe1934d')
REVIEWS = {
    'read-42': ('842d6b5880907dbf7e05c1ed01cb121b00ea3d8bfe67253b255f23bf95936b79',
                '71725ace52494727d89c3fb8214cdb3b92ecf95bbf4cf5b8a765839b5d13d3c9'),
    'digit-pairs': ('7a23a53dc42670f94e84e31119c74c08391e858eb0afb18dd269df7f16f3c192',
                    '2597d4380a6b23e43316683c952d0333e74c78e93730730ecf64cdbc6d99563a')
}


def review(game, name):
    folder = HERE.parents[1] / name
    order, marks = REVIEWS[name]
    rows = json.loads(checked(folder / 'order.json', order).read_bytes())['order']
    text = checked(folder / 'marks.txt', marks).read_text().strip()
    labels = [{'W': '42', 'U': 'U'}.get(c, 'other') for c in text] if name == 'read-42' else text.split()
    ids, truth = zip(*[(i, y) for (g, i, _), y in zip(rows, labels, strict=True) if g == game])
    return np.array(ids), np.array(truth)


def evaluate(game, features):
    with np.load(checked(STORE / f'pred-{game}.npz', BASE[game])) as data:
        kit = data['kit'][:, -1] > 0
        base = (data['score'][:, 1] >= .95) & kit
    calls = {'baseline': base}
    for name, model in models():
        scores = transfer(model, 1-game, game, features)
        assert scores.shape == base.shape and not scores[~kit].any()
        for threshold in (.95, .80):
            key = f'{name}-{threshold:.2f}'
            calls[key] = scores >= threshold
            calls['both-' + key] = base & calls[key]
    a, b = [review(game, name) for name in REVIEWS]
    assert not set(a[0]).intersection(b[0])
    ids, y = [np.concatenate(parts) for parts in zip(a, b)]
    assert len(ids) == len(set(ids)) == 528 and min(ids) >= 0 and max(ids) < len(base)
    for name, decisions in calls.items():
        found = y[decisions[ids]]
        counts = [int((found == label).sum()) for label in ('42', 'U', '15')]
        true, unclear, fifteen = counts
        row = [true, len(found)-true-unclear, unclear, fifteen]
        if name == 'baseline':
            assert row[:3] == [[47, 1, 3], [28, 34, 8]][game]
        print(game, name, *row)


if __name__ == '__main__':
    assert __debug__
    print('game method correct false unclear explicit15')
    from functools import lru_cache
    for features in (digits, combined):
        print(features.__name__)
        cached = lru_cache(maxsize=2)(features)
        for game in (0, 1):
            evaluate(game, cached)
