import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: root
    property var bar: null
    property string moduleName: ""
    property var settings: ({})
    property int cpu: 0
    property int ram: 0
    property int disk: 0
    property bool ready: false
    property int hp: Math.max(0, 100 - ram)
    property int mp: Math.max(0, 100 - cpu)
    property string activeDetail: ""
    property var details: ({})
    property string detailError: ""
    readonly property string hudDir: Quickshell.env("HOME") + "/.config/omarchy/dcc-portable/plugins/dcc-hud"
    implicitWidth: hudRow.implicitWidth + 8
    implicitHeight: 34

    function showDetail(section) {
        if (activeDetail === section && detailPopup.visible) {
            detailPopup.visible = false
            activeDetail = ""
            return
        }
        activeDetail = section
        detailError = ""
        details = ({})
        detailPopup.visible = true
        if (!detailProcess.running) detailProcess.running = true
    }

    Row {
        id: hudRow
        anchors.centerIn: parent
        spacing: 9
        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: "♛"
            color: "#C9A4EE"
            font.pixelSize: 19
        }
        Repeater {
            model: [
                { key: "ram", label: "HP", value: root.hp, color: "#E75C78", ink: "#FF9BAA" },
                { key: "cpu", label: "MP", value: root.mp, color: "#A66AE8", ink: "#D5A8FF" },
                { key: "disk", label: "LOOT", value: root.disk, color: "#E8A64E", ink: "#F3C56C" }
            ]
            delegate: Item {
                width: 80
                height: 29
                Column {
                    anchors.centerIn: parent
                    spacing: 4
                    Text {
                        text: root.ready ? modelData.label + " " + modelData.value + "%" : modelData.label + " --"
                        color: modelData.ink
                        font.pixelSize: 10
                        font.bold: true
                    }
                    Rectangle {
                        width: 78
                        height: 5
                        radius: 3
                        color: "#34273E"
                        Rectangle {
                            width: parent.width * Math.max(0, Math.min(100, modelData.value)) / 100
                            height: parent.height
                            radius: 3
                            color: modelData.color
                            Behavior on width { NumberAnimation { duration: 350 } }
                        }
                    }
                }
                Rectangle {
                    anchors.fill: parent
                    radius: 5
                    color: mouse.containsMouse || (root.activeDetail === modelData.key && detailPopup.visible) ? "#372742" : "transparent"
                    z: -1
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.showDetail(modelData.key)
                }
            }
        }
    }

    PopupWindow {
        id: detailPopup
        visible: false
        anchor.item: root
        anchor.rect: Qt.rect(0, root.height, root.width, 0)
        implicitWidth: 330
        implicitHeight: detailColumn.implicitHeight + 30
        color: "transparent"
        Rectangle {
            anchors.fill: parent
            radius: 10
            color: "#211629"
            border.color: "#56416B"
            border.width: 1
            Column {
                id: detailColumn
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 15
                spacing: 10
                Row {
                    width: parent.width
                    spacing: 8
                    Text {
                        text: root.activeDetail === "ram" ? "♥  HP · MEMORY" : root.activeDetail === "cpu" ? "✦  MP · PROCESSOR" : "◆  LOOT · STORAGE"
                        color: "#D5A8FF"
                        font.pixelSize: 14
                        font.bold: true
                    }
                    Item { width: Math.max(0, parent.width - 210); height: 1 }
                    Text {
                        text: "✕"
                        color: "#E7D6F2"
                        font.pixelSize: 15
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: detailPopup.visible = false }
                    }
                }
                Text {
                    width: parent.width
                    wrapMode: Text.Wrap
                    color: "#E7D6F2"
                    font.family: "monospace"
                    font.pixelSize: 11
                    text: root.detailError ? root.detailError :
                          !root.details[root.activeDetail] ? "Loading system details…" :
                          root.details[root.activeDetail].summary
                }
                Rectangle { width: parent.width; height: 1; color: "#453252" }
                Text {
                    width: parent.width
                    wrapMode: Text.Wrap
                    color: "#CBB8D8"
                    font.family: "monospace"
                    font.pixelSize: 11
                    text: root.details[root.activeDetail] ? root.details[root.activeDetail].body : ""
                }
                Text {
                    text: "Click the active meter again to close"
                    color: "#8F7B9C"
                    font.pixelSize: 10
                }
            }
        }
    }

    Process {
        id: monitor
        command: ["python3", root.hudDir + "/metrics.py"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var data = JSON.parse(this.text.trim())
                    var c = Number(data.cpu), r = Number(data.ram), d = Number(data.disk)
                    if (!isFinite(c) || !isFinite(r) || !isFinite(d)) throw new Error("invalid metrics")
                    root.cpu = Math.round(Math.max(0, Math.min(100, c)))
                    root.ram = Math.round(Math.max(0, Math.min(100, r)))
                    root.disk = Math.round(Math.max(0, Math.min(100, d)))
                    root.ready = true
                } catch (e) { console.warn("DCC HUD metrics: " + e) }
            }
        }
    }
    Timer {
        interval: 3000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            if (!monitor.running) monitor.running = true
            if (detailPopup.visible && !detailProcess.running) detailProcess.running = true
        }
    }
    Process {
        id: detailProcess
        command: ["python3", root.hudDir + "/details.py"]
        stdout: StdioCollector {
            onStreamFinished: {
                try { root.details = JSON.parse(this.text.trim()); root.detailError = "" }
                catch (e) { root.detailError = "Could not read system details: " + e }
            }
        }
    }
}
