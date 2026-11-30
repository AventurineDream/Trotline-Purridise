try:
    import numpy as _np
except Exception as e:
    raise ImportError("numpy is required but could not be imported") from e
# Re-export all public attributes of the real numpy module
for name in dir(_np):
    if not name.startswith('_'):
        globals()[name] = getattr(_np, name)
