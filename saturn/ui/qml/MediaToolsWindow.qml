import QtQuick
import QtQuick.Window
import QtQuick.Layouts
import QtQuick.Controls.Basic as C

// Outils médias : couper, compresser ou transformer en GIF une vidéo ; convertir des images, filigrane.
Window {
    id: win
    property string tab: "video"
    property string video: ""
    property var pictures: []
    property string quality: "medium"
    property string format: "jpeg"
    property string position: "bottom-right"
    readonly property var info: Saturn.state("media_tools", Saturn.statesRevision) || ({})
    readonly property var results: info.results || []
    readonly property var recorder: Saturn.state("recorder", Saturn.statesRevision)

    width: 620
    // The height follows what the tab shows: no empty space under the last card.
    readonly property real fit: Math.ceil(content.implicitHeight) + 32
    height: fit
    minimumWidth: 480
    minimumHeight: fit
    maximumHeight: fit
    title: qsTr("Saturn — Media tools")
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.Window

    function open(argument) {
        Saturn.loadState("media_tools")
        Saturn.loadState("recorder")
        if (argument) {
            if (/\.(png|jpe?g|webp|bmp|gif|tiff?)$/i.test(argument)) { tab = "images"; pictures = [argument] }
            else { tab = "video"; video = argument }
        }
        show(); raise(); requestActivate()
    }
    function name(path) { return path ? path.split("/").pop() : "" }
    function run(action, params) { Saturn.ask("media_tools", action, params) }

    Shortcut { sequences: ["Escape", StandardKey.Close]; onActivated: win.close() }

    component Label: Text {
        property int size: 12
        color: Theme.textMuted; elide: Text.ElideRight; textFormat: Text.PlainText
        font.family: Theme.displayFont; font.pixelSize: size
    }
    component Field: C.TextField {
        implicitWidth: 90
        color: Theme.text
        font.family: Theme.monoFont; font.pixelSize: 13
        background: Rectangle { radius: 8; color: Theme.surface; border.width: 1; border.color: parent.activeFocus ? Theme.accent : Theme.border }
    }

    Rectangle {
        anchors.fill: parent
        radius: 16
        color: Theme.background
        border.width: 1
        border.color: Theme.border

        DropArea {
            anchors.fill: parent
            keys: ["text/uri-list"]
            onDropped: (drop) => {
                const files = drop.urls.map(url => decodeURIComponent(url.toString().replace("file://", "")))
                const pics = files.filter(f => /\.(png|jpe?g|webp|bmp|gif|tiff?)$/i.test(f))
                if (pics.length) { win.tab = "images"; win.pictures = pics }
                else if (files.length) { win.tab = "video"; win.video = files[0] }
                drop.acceptProposedAction()
            }
        }

        ColumnLayout {
            id: content
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 16
            spacing: 14

            RowLayout {
                Layout.fillWidth: true
                spacing: 10
                Icon { name: "sliders"; size: 18; tint: Theme.textMuted }
                Text { text: qsTr("Media tools"); color: "#FFFFFF"; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 700 }); font.pixelSize: 16 }
                Item { Layout.fillWidth: true; implicitHeight: 24
                       DragHandler { target: null; onActiveChanged: if (active) win.startSystemMove() } }
                Chip { Layout.fillWidth: false; icon: "video"; text: qsTr("Video"); checked: win.tab === "video"; onClicked: win.tab = "video" }
                Chip { Layout.fillWidth: false; icon: "file"; text: qsTr("Images"); checked: win.tab === "images"; onClicked: win.tab = "images" }
                IconButton { icon: "x"; label: qsTr("Close"); onClicked: win.close() }
            }

            // -- vidéo --------------------------------------------------------------------------
            ColumnLayout {
                visible: win.tab === "video"
                Layout.fillWidth: true
                spacing: 12
                Card {
                    padding: 12; spacing: 8
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Label { Layout.fillWidth: true; size: 13; color: win.video ? Theme.text : Theme.textFaint; text: win.video ? win.name(win.video) : qsTr("Drop a video here, or choose one") }
                        ActionButton { compact: true; icon: "folder"; text: qsTr("Choose"); onClicked: { const f = Saturn.pickFiles(false); if (f.length) win.video = f[0] } }
                        ActionButton { compact: true; icon: "video"; text: qsTr("Latest recording"); visible: !!(win.recorder && win.recorder.last); onClicked: win.video = win.recorder.last }
                    }
                }
                Card {
                    padding: 12; spacing: 8
                    Label { text: qsTr("Trim (in seconds, empty = to the end)") }
                    RowLayout {
                        spacing: 8
                        Label { text: qsTr("From") }
                        Field { id: start; placeholderText: "0" }
                        Label { text: qsTr("To") }
                        Field { id: end; placeholderText: qsTr("end") }
                        Item { Layout.fillWidth: true }
                        ActionButton { compact: true; text: qsTr("Trim"); enabled: !!win.video && !win.info.busy; onClicked: win.run("trim", { path: win.video, start: Number(start.text) || 0, end: Number(end.text) || 0 }) }
                        ActionButton { compact: true; text: "GIF"; enabled: !!win.video && !win.info.busy; onClicked: win.run("gif", { path: win.video, start: Number(start.text) || 0, end: Number(end.text) || 0 }) }
                    }
                }
                Card {
                    padding: 12; spacing: 8
                    Label { text: qsTr("Compress") }
                    RowLayout {
                        spacing: 6
                        Repeater {
                            model: [["light", qsTr("Light · 1080p")], ["medium", qsTr("Medium · 720p")], ["strong", qsTr("Strong · 480p")]]
                            delegate: Chip { required property var modelData; Layout.fillWidth: false; text: modelData[1]; checked: win.quality === modelData[0]; onClicked: win.quality = modelData[0] }
                        }
                        Item { Layout.fillWidth: true }
                        ActionButton { compact: true; variant: "primary"; text: qsTr("Compress"); enabled: !!win.video && !win.info.busy; onClicked: win.run("compress", { path: win.video, quality: win.quality }) }
                    }
                }
            }

            // -- images -------------------------------------------------------------------------
            ColumnLayout {
                visible: win.tab === "images"
                Layout.fillWidth: true
                spacing: 12
                Card {
                    padding: 12; spacing: 8
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Label { Layout.fillWidth: true; size: 13; color: win.pictures.length ? Theme.text : Theme.textFaint
                                text: win.pictures.length === 0 ? qsTr("Drop images here, or choose them") : win.pictures.length === 1 ? win.name(win.pictures[0]) : qsTr("%n image|%n images", "", win.pictures.length) }
                        ActionButton { compact: true; icon: "folder"; text: qsTr("Choose"); onClicked: { const f = Saturn.pickFiles(true); if (f.length) win.pictures = f } }
                    }
                }
                Card {
                    padding: 12; spacing: 8
                    Label { text: qsTr("Convert") }
                    RowLayout {
                        spacing: 6
                        Repeater {
                            model: [["jpeg", "JPEG"], ["png", "PNG"], ["webp", "WebP"]]
                            delegate: Chip { required property var modelData; Layout.fillWidth: false; text: modelData[1]; checked: win.format === modelData[0]; onClicked: win.format = modelData[0] }
                        }
                        Label { text: "  " + qsTr("Max width") }
                        Field { id: maxWidth; placeholderText: qsTr("no limit"); implicitWidth: 80 }
                        Item { Layout.fillWidth: true }
                        ActionButton { compact: true; text: qsTr("Convert"); enabled: win.pictures.length > 0 && !win.info.busy; onClicked: win.run("convert", { paths: win.pictures, format: win.format, max_width: Number(maxWidth.text) || 0 }) }
                    }
                }
                Card {
                    padding: 12; spacing: 8
                    Label { text: qsTr("Watermark") }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 6
                        Field { id: mark; Layout.fillWidth: true; placeholderText: qsTr("Watermark text"); font.family: Theme.displayFont }
                        Repeater {
                            model: [["top-left", "↖"], ["top-right", "↗"], ["center", "•"], ["bottom-left", "↙"], ["bottom-right", "↘"]]
                            delegate: Chip { required property var modelData; Layout.fillWidth: false; text: modelData[1]; checked: win.position === modelData[0]; onClicked: win.position = modelData[0] }
                        }
                        ActionButton { compact: true; text: qsTr("Apply"); enabled: win.pictures.length > 0 && !win.info.busy; onClicked: win.run("watermark", { paths: win.pictures, text: mark.text, position: win.position }) }
                    }
                }
            }

            // -- résultat --------------------------------------------------------------------
            Card {
                padding: 12
                visible: !!(win.info.busy || win.info.error || win.results.length)
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    Label { Layout.fillWidth: true; size: 13; color: win.info.error ? Theme.danger : Theme.text
                            text: win.info.busy ? qsTr("Processing…") : win.info.error ? win.info.error
                                  : (win.results.length === 1 ? qsTr("Ready: %1").arg(win.name(win.results[0])) : qsTr("%n file ready|%n files ready", "", win.results.length)) }
                    ActionButton { compact: true; icon: "folder"; text: qsTr("Show"); visible: !win.info.busy && win.results.length > 0; onClicked: Saturn.revealFile(win.results[0]) }
                }
            }
        }
    }
}
