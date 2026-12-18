import QtQuick
import qs.Ui
import qs.Commons

CursorSurface {
    id: root

    // Princess Donut royal gold
    accent: "#FFB15C"

    // Amethyst hover surface
    fill: Util.alpha("#684A91", 0.22)

    // Royal gold current/selected surface
    currentFill: Util.alpha("#FFB15C", 0.22)
}
