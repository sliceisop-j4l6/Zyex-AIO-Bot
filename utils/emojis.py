# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""Compatibility facade for older cogs that import this module as ``E``."""
from vision.emojis import E as _REGISTRY

E = _REGISTRY


def __getattr__(name: str) -> str:
    if name in _REGISTRY:
        return _REGISTRY[name]
    raise AttributeError(f"Unknown zyex emoji key: {name}")


__all__ = ["E"]

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
