import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: root
    visible: true
    width: 1024
    height: 600
    title: "Terminal tracteur - " + backend.tractorName
    color: "#0e1216"

    header: Rectangle {
        height: 52
        color: "#1a2027"
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 12
            spacing: 16
            Label {
                text: backend.tractorName + "  |  " + backend.outilName
                color: "#e8ecef"
                font.pixelSize: 18
                font.bold: true
                Layout.fillWidth: true
            }
            Label {
                text: (backend.rtk ? "RTK" : "GPS") + " q" + backend.fixQuality + "  " + backend.sats + " sat  HDOP " + backend.hdop.toFixed(1)
                color: backend.rtk ? "#7ee787" : "#f0b429"
                font.pixelSize: 15
            }
            Label {
                text: "XTE " + backend.xteM.toFixed(2) + " m"
                color: backend.hasLine ? "#ffd166" : "#8b949e"
                font.pixelSize: 15
            }
            Label {
                text: "Passe " + backend.passIndex
                color: "#e8ecef"
                font.pixelSize: 15
            }
        }
    }

    SwipeView {
        id: pages
        anchors.fill: parent
        currentIndex: footer.currentIndex

        Page {
            background: Rectangle { color: "#0e1216" }
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12
                Label {
                    text: "Terminal tactile"
                    color: "#e8ecef"
                    font.pixelSize: 28
                    font.bold: true
                }
                Label {
                    text: "Outil attelé : " + backend.outilName
                    color: "#8b949e"
                    font.pixelSize: 16
                }
                GridLayout {
                    columns: 2
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Repeater {
                        model: [
                            {t: "Carte (guidage + zones travaillées)", page: 1},
                            {t: "Coupure de tronçons", page: 2},
                            {t: "Bus ISOBUS", page: 3},
                            {t: "Guidage ligne AB", page: 4}
                        ]
                        Button {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            text: modelData.t
                            font.pixelSize: 20
                            onClicked: footer.currentIndex = modelData.page
                        }
                    }
                }
                Button {
                    Layout.fillWidth: true
                    implicitHeight: 64
                    text: "ARRÊT D'URGENCE (tout OFF)"
                    font.pixelSize: 22
                    font.bold: true
                    background: Rectangle { color: "#b3261e"; radius: 8 }
                    contentItem: Label {
                        text: parent.text
                        color: "white"
                        font: parent.font
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                    onClicked: backend.emergencyStop()
                }
            }
        }

        Page {
            background: Rectangle { color: "#0e1216" }
            Canvas {
                id: map
                anchors.fill: parent
                property real scale: 3.0
                Connections {
                    target: backend
                    function onUpdate() { map.requestPaint() }
                }
                onPaint: {
                    var ctx = getContext("2d")
                    ctx.fillStyle = "#0e1216"
                    ctx.fillRect(0, 0, width, height)
                    var cx = width / 2
                    var cy = height / 2
                    var cells = backend.workedCells
                    ctx.fillStyle = "rgba(60,160,60,0.45)"
                    for (var i = 0; i < cells.length; i++) {
                        var px = cx + (cells[i][0] - backend.x) * map.scale
                        var py = cy - (cells[i][1] - backend.y) * map.scale
                        ctx.fillRect(px - map.scale / 2, py - map.scale / 2, map.scale, map.scale)
                    }
                    if (backend.hasLine) {
                        ctx.strokeStyle = "#ffd166"
                        ctx.lineWidth = 2
                        ctx.beginPath()
                        ctx.moveTo(cx + (backend.lineA[0] - backend.x) * map.scale, cy - (backend.lineA[1] - backend.y) * map.scale)
                        ctx.lineTo(cx + (backend.lineB[0] - backend.x) * map.scale, cy - (backend.lineB[1] - backend.y) * map.scale)
                        ctx.stroke()
                    }
                    ctx.save()
                    ctx.translate(cx, cy)
                    ctx.rotate(backend.headingDeg * Math.PI / 180)
                    ctx.fillStyle = "#4da3ff"
                    ctx.beginPath()
                    ctx.moveTo(0, -14)
                    ctx.lineTo(10, 10)
                    ctx.lineTo(-10, 10)
                    ctx.closePath()
                    ctx.fill()
                    ctx.restore()
                    var n = backend.states.length
                    if (n > 0) {
                        var bw = Math.min(width - 40, n * 64)
                        var bx = (width - bw) / 2
                        var by = height - 36
                        for (var j = 0; j < n; j++) {
                            ctx.fillStyle = backend.states[j] ? "#3fb950" : "#f85149"
                            ctx.fillRect(bx + j * (bw / n) + 2, by, bw / n - 4, 24)
                        }
                    }
                }
            }
        }

        Page {
            background: Rectangle { color: "#0e1216" }
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12
                Switch {
                    text: "Marche générale (semis / travail)"
                    checked: backend.masterOn
                    font.pixelSize: 20
                    onToggled: backend.setMaster(checked)
                }
                GridLayout {
                    columns: 3
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Repeater {
                        model: backend.states.length
                        Button {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            text: "Tronçon " + (index + 1)
                            font.pixelSize: 20
                            background: Rectangle {
                                color: backend.states[index] ? "#238636" : "#6e2b2b"
                                radius: 8
                            }
                            onClicked: backend.toggleSection(index)
                        }
                    }
                }
            }
        }

        Page {
            background: Rectangle { color: "#0e1216" }
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12
                Label {
                    text: "Bus ISOBUS (can0 @ 250 kbit/s)"
                    color: "#e8ecef"
                    font.pixelSize: 22
                    font.bold: true
                }
                Label {
                    text: "ECU détectées : " + backend.ecuCount
                    color: "#8b949e"
                    font.pixelSize: 16
                }
                ListView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    model: backend.ecuList
                    delegate: Label {
                        text: modelData
                        color: "#e8ecef"
                        font.pixelSize: 16
                        padding: 8
                    }
                }
                Label {
                    text: "En mode simulation, un ECU fictif reçoit les états de tronçons. Pour un vrai bus ISO 11783-10 (VT + Task Controller), voir docs/isobus.md."
                    color: "#8b949e"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }
        }

        Page {
            background: Rectangle { color: "#0e1216" }
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12
                Label {
                    text: "Guidage ligne AB"
                    color: "#e8ecef"
                    font.pixelSize: 22
                    font.bold: true
                }
                Label {
                    text: "Mode : " + backend.guidanceMode
                    color: "#8b949e"
                    font.pixelSize: 16
                }
                RowLayout {
                    spacing: 12
                    Button {
                        text: "Définir A"
                        font.pixelSize: 20
                        implicitHeight: 56
                        onClicked: backend.setPointA()
                    }
                    Button {
                        text: "Définir B"
                        font.pixelSize: 20
                        implicitHeight: 56
                        onClicked: backend.setPointB()
                    }
                    Button {
                        text: "Reset"
                        font.pixelSize: 20
                        implicitHeight: 56
                        onClicked: backend.resetGuidance()
                    }
                }
                Label {
                    text: "Erreur transversale : " + backend.xteM.toFixed(2) + " m — passe estimée n° " + backend.passIndex
                    color: "#e8ecef"
                    font.pixelSize: 16
                }
            }
        }
    }

    footer: TabBar {
        id: footer
        width: parent.width
        TabButton { text: "Accueil"; onClicked: footer.currentIndex = 0 }
        TabButton { text: "Carte"; onClicked: footer.currentIndex = 1 }
        TabButton { text: "Tronçons"; onClicked: footer.currentIndex = 2 }
        TabButton { text: "ISOBUS"; onClicked: footer.currentIndex = 3 }
        TabButton { text: "Guidage"; onClicked: footer.currentIndex = 4 }
    }
}
