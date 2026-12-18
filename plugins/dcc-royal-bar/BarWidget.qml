import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io

Item {
    id: root

    property var bar: null
    property string moduleName: "dcc-royal-bar"
    property var settings: ({})

    property int cpu: 0
    property int ram: 0
    property int disk: 0
    property string room: "..."
    property bool ready: false
    property string error: ""

    readonly property string script:
        Quickshell.env("HOME") +
        "/.config/omarchy/dcc-portable/plugins/dcc-royal-bar/dashboard.py"

    implicitWidth: 125
    implicitHeight: 40

    function toggleDashboard() {
        dashboard.visible = !dashboard.visible
        if (dashboard.visible && !metrics.running)
            metrics.running = true
    }

    Rectangle {
        anchors.fill: parent
        anchors.margins: 0
        radius: 5

        color: trigger.containsMouse || dashboard.visible
               ? "#38234D" : "#15101F"
        border.color: trigger.containsMouse || dashboard.visible ? "#FFB15C" : "#684A91"
        border.width: 1

        Row {
            anchors.centerIn: parent
            spacing: 8

            Text {
                text: "▣"
                color: "#A78BFA"
                font.pixelSize: 19
                anchors.verticalCenter: parent.verticalCenter
            }

            Column {
                spacing: 1

                Text {
                    text: "DUNGEON\nSYSTEM"
                    horizontalAlignment: Text.AlignHCenter
                    color: "#C4B5FD"
                    font.pixelSize: 10
                    font.bold: true
                    font.letterSpacing: 1
                }


            }
        }

        MouseArea {
            id: trigger
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.toggleDashboard()
        }
    }

    PopupWindow {
        id: dashboard
        visible: false

        anchor.item: root
        anchor.rect: Qt.rect(0, root.height, root.width, 0)

        implicitWidth: 350
        implicitHeight: 370
        color: "transparent"

        Rectangle {
            anchors.fill: parent
            radius: 10
            color: "#15101F"
            border.color: "#A78BFA"
            border.width: 1

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true

                    ColumnLayout {
                        spacing: 3

                        Text {
                            text: "⚔ DUNGEON COMMAND CENTER"
                            color: "#C4B5FD"
                            font.pixelSize: 13
                            font.bold: true
                        }

                        Text {
                            text: "SYSTEM STATUS"
                            color: "#9B8BAD"
                            font.pixelSize: 10
                        }
                    }

                    Item { Layout.fillWidth: true }

                    Text {
                        text: "✕"
                        color: "#EEE7F2"
                        font.pixelSize: 18

                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: dashboard.visible = false
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 1
                    color: "#463650"
                }

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 55
                    radius: 5
                    color: "#21172D"
                    border.color: "#463650"

                    Column {
                        anchors.centerIn: parent
                        spacing: 4

                        Text {
                            text: "CURRENT DUNGEON ROOM"
                            color: "#9B8BAD"
                            font.pixelSize: 10
                            anchors.horizontalCenter: parent.horizontalCenter
                        }

                        Text {
                            text: "ROOM " + root.room
                            color: "#F4EDFF"
                            font.pixelSize: 17
                            font.bold: true
                            anchors.horizontalCenter: parent.horizontalCenter
                        }
                    }
                }

                Repeater {
                    model: [
                        { title: "MP · PROCESSOR", key: "cpu" },
                        { title: "HP · MEMORY", key: "ram" },
                        { title: "LOOT · STORAGE", key: "disk" }
                    ]

                    delegate: ColumnLayout {
                        required property var modelData
                        Layout.fillWidth: true
                        spacing: 5

                        readonly property int usage:
                            modelData.key === "cpu" ? root.cpu :
                            modelData.key === "ram" ? root.ram : root.disk

                        RowLayout {
                            Layout.fillWidth: true

                            Text {
                                text: modelData.title
                                color: "#D8C8FF"
                                font.pixelSize: 11
                            }

                            Item { Layout.fillWidth: true }

                            Text {
                                text: root.ready ? usage + "%" : "..."
                                color: "#EEE7F2"
                                font.pixelSize: 11
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 8
                            radius: 4
                            color: "#30243E"
                            clip: true

                            Rectangle {
                                width: parent.width *
                                       Math.max(0, Math.min(100, usage)) / 100
                                height: parent.height
                                radius: 4
                                color: "#A78BFA"

                                Behavior on width {
                                    NumberAnimation { duration: 250 }
                                }
                            }
                        }
                    }
                }

                Text {
                    Layout.fillWidth: true
                    text: root.error
                    visible: root.error !== ""
                    wrapMode: Text.Wrap
                    color: "#FF9C9C"
                    font.pixelSize: 10
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 1
                    color: "#463650"
                }

                Text {
                    text: "DUNGEON CONTROLS"
                    color: "#C4B5FD"
                    font.pixelSize: 10
                    font.bold: true
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Repeater {
                        model: [
                            { title: "TERMINAL", symbol: "⌘",
                              command: "xdg-terminal-exec" },
                            { title: "FILES", symbol: "▣",
                              command: "xdg-open \"$HOME\"" },
                            { title: "SETTINGS", symbol: "⚙",
                              command: "omarchy-menu" }
                        ]

                        delegate: Rectangle {
                            required property var modelData

                            Layout.fillWidth: true
                            height: 48
                            radius: 5
                            color: action.containsMouse ? "#493167" : "#30213F"
                            border.color: "#604A78"

                            Column {
                                anchors.centerIn: parent
                                spacing: 3

                                Text {
                                    text: modelData.symbol
                                    color: "#C4B5FD"
                                    font.pixelSize: 17
                                    anchors.horizontalCenter: parent.horizontalCenter
                                }

                                Text {
                                    text: modelData.title
                                    color: "#EEE7F2"
                                    font.pixelSize: 9
                                    anchors.horizontalCenter: parent.horizontalCenter
                                }
                            }

                            MouseArea {
                                id: action
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor

                                onClicked: {
                                    dashboard.visible = false
                                    if (root.bar)
                                        root.bar.run(modelData.command)
                                }
                            }
                        }
                    }
                }

                Item { Layout.fillHeight: true }
            }
        }
    }

    Process {
        id: metrics
        command: ["python3", root.script]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var data = JSON.parse(this.text.trim())
                    root.cpu = data.cpu
                    root.ram = data.ram
                    root.disk = data.disk
                    root.room = data.room
                    root.ready = true
                    root.error = ""
                } catch (e) {
                    root.error = "Metrics unavailable: " + e
                }
            }
        }
    }

    Timer {
        interval: 3000
        repeat: true
        running: dashboard.visible
        triggeredOnStart: true

        onTriggered: {
            if (!metrics.running)
                metrics.running = true
        }
    }
}
