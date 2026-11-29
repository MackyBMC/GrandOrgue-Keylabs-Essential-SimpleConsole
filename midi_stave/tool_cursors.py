"""Small drawn mouse cursors for the stave / piano roll tools (size and colours are choices in the roll's View menu).

CHANGELOG
2026-11-29  App-wide set (v2.0.9-95): pointer hand, resize (horizontal / vertical / diagonals), move, grab / grabbing, cross and not-allowed cursors too; size, palette and an on / off switch are shared app settings (prefs / set_pref) read by the cursor theme of the main window.
2026-11-28  New: arrow / pencil / eraser / toe / heel / slice / mute cursors drawn at 16-32 px in a light, dark or accent palette, replacing the large stock shapes.
"""
from PySide6.QtCore import QPointF, QSettings, Qt
from PySide6.QtGui import QColor, QCursor, QFont, QPainter, QPen, QPixmap, QPolygonF

SIZES = (16, 20, 24, 32)
PALETTES = {"light": ("#ffffff", "#101418"), "dark": ("#101418", "#ffffff"), "accent": ("#ff9a1f", "#101418")}   # (fill, outline)


def prefs():
    """{"enabled": bool, "size": int, "palette": str} - shared by the whole app (main window, Stave Station, Piano Roll)."""
    store = QSettings("KeyLabGrandOrgue", "Cursors")
    try:
        size = int(str(store.value("size", 20)))
    except (TypeError, ValueError):
        size = 20
    palette = str(store.value("palette", "light"))
    return {"enabled": str(store.value("enabled", "true")).lower() != "false", "size": size if size in SIZES else 20,
            "palette": palette if palette in PALETTES else "light"}


def set_pref(key, value):
    QSettings("KeyLabGrandOrgue", "Cursors").setValue(key, "true" if value is True else ("false" if value is False else value))


def make(kind, size=20, palette="light"):
    """A QCursor for tool `kind` ('select', 'add', 'erase', 'toe', 'heel', 'slice', 'mute'); the hot spot is the tip (select / add) or the centre."""
    size = size if size in SIZES else 20
    fill, edge = (QColor(c) for c in PALETTES.get(palette, PALETTES["light"]))
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    u = size / 20.0
    w = max(1.0, u * 1.4)
    hot = (size // 2, size // 2)

    def stroke(width, colour):
        pen = QPen(colour, width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)

    def line_twice(x1, y1, x2, y2):
        stroke(w + 2 * u, edge)
        p.drawLine(QPointF(x1 * u, y1 * u), QPointF(x2 * u, y2 * u))
        stroke(w, fill)
        p.drawLine(QPointF(x1 * u, y1 * u), QPointF(x2 * u, y2 * u))

    if kind == "select":
        poly = QPolygonF([QPointF(1.5 * u, 1.5 * u), QPointF(1.5 * u, 15 * u), QPointF(5 * u, 11.5 * u),
                          QPointF(8 * u, 18 * u), QPointF(10.5 * u, 17 * u), QPointF(7.5 * u, 10.5 * u), QPointF(12.5 * u, 10.5 * u)])
        stroke(max(1.0, u), edge)
        p.setBrush(fill)
        p.drawPolygon(poly)
        hot = (1, 1)
    elif kind == "add":                                       # pencil, tip at the lower left
        line_twice(3 * u, 17 * u, 15 * u, 5 * u)
        stroke(w, edge)
        p.drawPoint(QPointF(2.5 * u, 17.5 * u))
        hot = (int(2 * u), int(18 * u))
    elif kind == "erase":
        line_twice(4 * u, 4 * u, 16 * u, 16 * u)
        line_twice(16 * u, 4 * u, 4 * u, 16 * u)
    elif kind == "slice":
        line_twice(10 * u, 2 * u, 10 * u, 18 * u)
        line_twice(5 * u, 7 * u, 2 * u, 10 * u)
        line_twice(2 * u, 10 * u, 5 * u, 13 * u)
        line_twice(15 * u, 7 * u, 18 * u, 10 * u)
        line_twice(18 * u, 10 * u, 15 * u, 13 * u)
    elif kind in ("size_h", "size_v", "size_all", "size_bdiag", "size_fdiag"):
        def arrow(x1, y1, x2, y2):
            line_twice(x1 * u, y1 * u, x2 * u, y2 * u)
            import math
            ang = math.atan2(y2 - y1, x2 - x1)
            for da in (2.5, -2.5):
                line_twice(x2 * u, y2 * u, (x2 - 4 * math.cos(ang + da * 0.28)) * u, (y2 - 4 * math.sin(ang + da * 0.28)) * u)
        if kind in ("size_h", "size_all"):
            arrow(10, 10, 2, 10)
            arrow(10, 10, 18, 10)
        if kind in ("size_v", "size_all"):
            arrow(10, 10, 10, 2)
            arrow(10, 10, 10, 18)
        if kind == "size_bdiag":
            arrow(10, 10, 3, 17)
            arrow(10, 10, 17, 3)
        if kind == "size_fdiag":
            arrow(10, 10, 3, 3)
            arrow(10, 10, 17, 17)
    elif kind == "cross":
        line_twice(10 * u, 3 * u, 10 * u, 17 * u)
        line_twice(3 * u, 10 * u, 17 * u, 10 * u)
    elif kind == "forbidden":
        stroke(w + 2 * u, edge)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(10 * u, 10 * u), 7 * u, 7 * u)
        line_twice(5 * u, 15 * u, 15 * u, 5 * u)
        stroke(w, fill)
        p.drawEllipse(QPointF(10 * u, 10 * u), 7 * u, 7 * u)
    elif kind in ("hand", "grab", "grabbing"):
        from PySide6.QtGui import QPainterPath
        stroke(max(1.0, u), edge)
        p.setBrush(fill)
        palm = QPainterPath()
        palm.addRoundedRect(5 * u, 9 * u, 11 * u, 8 * u, 2.5 * u, 2.5 * u)
        p.drawPath(palm)
        if kind == "hand":                                    # pointing finger
            finger = QPainterPath()
            finger.addRoundedRect(7 * u, 2 * u, 3 * u, 9 * u, 1.5 * u, 1.5 * u)
            p.drawPath(finger)
            hot = (int(8.5 * u), int(2 * u))
        else:
            tops = 4 * u if kind == "grab" else 8 * u          # open: tall fingers; closed: knuckles only
            for k in range(4):
                f = QPainterPath()
                f.addRoundedRect((5 + 2.8 * k) * u, tops, 2.6 * u, 7 * u if kind == "grab" else 4 * u, 1.2 * u, 1.2 * u)
                p.drawPath(f)
    else:                                                     # toe / heel / mute: a bold letter
        font = QFont()
        font.setBold(True)
        font.setPixelSize(max(9, int(15 * u)))
        p.setFont(font)
        letter = {"toe": "T", "heel": "H", "mute": "M"}.get(kind, "?")
        path_pen = QPen(edge, max(1.0, u * 2.0))
        from PySide6.QtGui import QPainterPath
        path = QPainterPath()
        path.addText(size * 0.22, size * 0.82, font, letter)
        p.setPen(path_pen)
        p.setBrush(fill)
        p.drawPath(path)
    p.end()
    return QCursor(pix, hot[0], hot[1])
