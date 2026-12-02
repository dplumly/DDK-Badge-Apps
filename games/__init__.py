try:
    from typing import TYPE_CHECKING
except ImportError:
    TYPE_CHECKING = False

if TYPE_CHECKING:
    from _badge_globals import *  # noqa: F403

_BASE = "/system/apps/games"
_GAMES = ["worm", "zoooom", "tomato"]

_icons = {}
for _name in _GAMES:
    try:
        _icons[_name] = image.load(f"{_BASE}/{_name}/icon.png")
    except Exception:  # noqa: BLE001
        _icons[_name] = None

_idx = 0


def update():
    global _idx

    screen.pen = color.black
    screen.clear()

    if badge.pressed(BUTTON_A):
        _idx = (_idx - 1) % len(_GAMES)
    if badge.pressed(BUTTON_C):
        _idx = (_idx + 1) % len(_GAMES)
    if badge.pressed(BUTTON_B):
        launch(f"{_BASE}/{_GAMES[_idx]}")

    icon = _icons.get(_GAMES[_idx])
    if icon:
        screen.blit(icon, rect(8, 1, 24, 24))


on_exit = run(update).result
