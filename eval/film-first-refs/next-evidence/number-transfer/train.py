"""Cross-game experiments on private caches. No review files in training."""
import hashlib
from pathlib import Path

import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression

STORE = Path.home() / 'Movies/GloryLeague/Development/ruzzty/numbers194'
FEATURES = ('f3c431ef289a417748768bb1d808d85ec0ca56100da74065184cbd0e534d93cc',
            '8f9db5d3451ee704c94042d7715d57abb8b907e18ada4630810d4e8fd4386d74')
WEAK = ('1b199674ba2d012d3901c9d19a7527f1d51f9892e6a6d4e5071530feb1df4327',
        '19142bca03bb681b0928e91977c485c90709f061b1e3f312ebecc3e7144b45ee')


def checked(path, digest):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
            raise ValueError(f'Unexpected input {path.name}')
    return path


def digits(game):
    with np.load(checked(STORE / f'digits196/{game}.npz', FEATURES[game])) as data:
        return data['digits'], data['kit']


def transfer(model, source, target, features=digits):
    if {source, target} != {0, 1}:
        raise ValueError('Use separate games')
    x, _ = features(source)
    test, kit = features(target)
    with np.load(checked(STORE / f'weak-{source}.npz', WEAK[source])) as data:
        pos, neg = data['pos'], data['neg']
    if (pos & neg).any() or len(pos) != len(x) or kit.shape != (len(test),) or kit.dtype != bool:
        raise ValueError('Invalid alignment')
    keep = pos | neg
    model.fit(x[keep], pos[keep])
    scores = model.predict_proba(test)[:, list(model.classes_).index(True)]
    if scores.shape != kit.shape or not np.all((scores >= 0) & (scores <= 1)):
        raise ValueError('Invalid target probabilities')
    return np.where(kit, scores, 0.0)


def models():
    yield 'linear', LogisticRegression(class_weight='balanced', max_iter=500)
    yield 'trees', ExtraTreesClassifier(n_estimators=180, min_samples_leaf=2,
                                         class_weight='balanced', random_state=840914)


def combined(game):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'read-42'))
    from ink import decode
    from pins import TILES
    probs, kit = digits(game)
    with np.load(checked(STORE / f'{game}.npz', TILES[game])) as data:
        ink, gates = decode(data['tiles'])
    assert np.array_equal(gates[:, -1], kit)
    return np.column_stack((probs, ink.reshape(len(kit), -1))), kit
