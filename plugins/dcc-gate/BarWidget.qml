import QtQuick
import qs.Ui

BarWidget {
  id: root
  moduleName: "dcc-gate"

  implicitWidth: 42
  implicitHeight: 40

  Rectangle {
    id: gate
    anchors.centerIn: parent
    width: 38
    height: 40
    radius: 4

    color: mouse.containsMouse ? "#493167" : "#21172D"
    border.color: mouse.containsMouse ? "#FFB15C" : "#684A91"
    border.width: 1

    Text {
      anchors.centerIn: parent
      text: "⚔"
      color: "#D8C8FF"
      font.pixelSize: 22
      font.bold: true
    }

    MouseArea {
      id: mouse
      anchors.fill: parent
      hoverEnabled: true
      acceptedButtons: Qt.LeftButton | Qt.RightButton

      onClicked: function(event) {
        if (!root.bar) return

        if (event.button === Qt.RightButton) {
          root.bar.run("xdg-terminal-exec")
        } else {
          root.bar.run(
            "omarchy-shell shell toggle omarchy.menu '{\"menu\":\"root\"}'"
          )
        }
      }
    }
  }
}
