"""Load trusted, original random forests without retraining or rewriting artifacts."""
from pathlib import Path
import pickle, warnings, hashlib
import numpy as np
from sklearn.tree import _tree
from sklearn.exceptions import InconsistentVersionWarning

ROOT = Path(__file__).resolve().parent
class LegacyTree(_tree.Tree):
    """Bridge legacy tree-node layout to newer sklearn; preserve all learned values."""
    def __setstate__(self, state):
        old = state["nodes"]
        if "missing_go_to_left" not in old.dtype.names:
            nodes = np.zeros(old.shape, dtype=_tree.NODE_DTYPE)
            for field in old.dtype.names:
                nodes[field] = old[field]
            state = dict(state, nodes=nodes)
        # Old versions store weighted counts, modern sklearn trees use proportions.
        values = state["values"]
        sums = values.sum(axis=2, keepdims=True)
        state = dict(state, values=np.divide(values, sums, out=np.zeros_like(values), where=sums!=0))
        super().__setstate__(state)

class LegacyLoader(pickle.Unpickler):
    def find_class(self, module, name):
        if module == "sklearn.tree._tree" and name == "Tree":
            return LegacyTree
        return super().find_class(module, name)

def load_model(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InconsistentVersionWarning)
        with path.open("rb") as f:
            model = LegacyLoader(f).load()
    if type(model).__name__ != "RandomForestClassifier":
        raise ValueError("Unexpected model type")
    for estimator in [model, *model.estimators_]:
        if not hasattr(estimator, "n_features_in_"):
            estimator.n_features_in_ = estimator.__dict__.get("n_features_", getattr(estimator, "tree_", None).n_features if hasattr(estimator,"tree_") else model.estimators_[0].tree_.n_features)
        if not hasattr(estimator, "monotonic_cst"):
            estimator.monotonic_cst = None
    if not hasattr(model, "estimator_"):
        model.estimator_ = model.base_estimator_
    model.estimator = model.estimator_
    return model

MODELS = {}
ISSUES = {}
for name in ("heart","liver","diabetes","kidney","cancer"):
    try:
        MODELS[name] = load_model(ROOT / "models" / (name+".pkl"))
    except Exception as exc:
        ISSUES[name] = str(exc)

def predict(name, values):
    if name not in MODELS:
        raise RuntimeError("The original model is unavailable. Check model status and dependencies.")
    m = MODELS[name]
    if len(values) != m.n_features_in_:
        raise ValueError("Unexpected feature count")
    vector = np.asarray([values], dtype=np.float64)
    if not np.isfinite(vector).all():
        raise ValueError("All values must be finite")
    return int(m.predict(vector)[0])

def model_info(name):
    model = MODELS.get(name)
    path = ROOT / "models" / (name+".pkl")
    return {"available": model is not None, "algorithm": type(model).__name__ if model is not None else None,
            "feature_count": int(model.n_features_in_) if model is not None else None,
            "trees": len(model.estimators_) if model is not None else None,
            "classes": model.classes_.tolist() if model is not None else [],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None}
