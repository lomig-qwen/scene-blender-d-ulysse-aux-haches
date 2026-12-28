from hy3dshape.models import conditioner as _c
_R = (('attention.attention.query.', 'attention.q_proj.'), ('attention.attention.key.', 'attention.k_proj.'), ('attention.attention.value.', 'attention.v_proj.'), ('attention.output.dense.', 'attention.o_proj.'))
_old = _c.SingleImageEncoder.load_state_dict
def _load(self, sd, *a, **k):
    ici = set(self.state_dict()); out = {}
    for n, v in sd.items():
        if n not in ici:
            for x, y in _R: n = n.replace(x, y)
        out[n] = v
    return _old(self, out, *a, **k)
_c.SingleImageEncoder.load_state_dict = _load
