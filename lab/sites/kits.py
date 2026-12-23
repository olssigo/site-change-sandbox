"""The blocks of the other skeletons, looked up by name: a newsroom's, job and property portals',
a community's and a marketplace's, and two blog themes'.

``BLOCKS`` maps (block, form) to ``draw(v, sk, m, with_side)``; ``SIDE`` and ``MAIN`` map a name to
``draw(v, m)``; ``ABOVE`` maps the kind of bar above a list to ``draw(v, total)``. ``css_for`` gives
the rules a skeleton's blocks need.
"""

from __future__ import annotations

from . import blocks_app, blocks_blog, blocks_news, blocks_portal, layers

_KITS = (blocks_news, blocks_portal, blocks_app, blocks_blog, layers)

BLOCKS: dict = {}
SIDE: dict = {}
MAIN: dict = {}
ABOVE: dict = {}
for _kit in _KITS:
    for _table, _own in ((BLOCKS, _kit.BLOCKS), (SIDE, _kit.SIDE), (MAIN, _kit.MAIN), (ABOVE, _kit.ABOVE)):
        _clash = set(_table) & set(_own)
        assert not _clash, _clash
        _table.update(_own)


def css_for(skeleton_name: str) -> str:
    """The rules of the kits that draw this skeleton's blocks."""
    return "".join(kit.CSS for kit in _KITS if skeleton_name.split("-relaunch")[0] in kit.SKELETONS)
