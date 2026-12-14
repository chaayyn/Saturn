import QtQuick
import QtQuick.Layouts
import "Format.js" as Format

// Place prise par les caches. Rien n'est effacé sans confirmation.
ColumnLayout {
    id: page
    property var caches: []
    property var system: []
    property real total: 0
    property real freed: 0
    property bool loading: true
    spacing: 16

    function bytes(v) { return Format.size(v) }
    function scan() { loading = true; Saturn.ask("cleaner", "scan", {}) }
    Component.onCompleted: scan()
    Connections {
        target: Saturn
        function onAnswered(module, action, result) {
            if (module !== "cleaner") return
            page.loading = false
            if (result.error || result.caches === undefined) return
            page.caches = result.caches
            page.system = result.system
            page.total = result.total
            if (action === "clean") page.freed = result.freed
        }
    }
    component Title: Text { color: Theme.text; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 600 }); font.pixelSize: 15 }
    component Note: Text { Layout.fillWidth: true; color: Theme.textMuted; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 450 }); font.pixelSize: 12; wrapMode: Text.WordWrap; textFormat: Text.PlainText }
    component Line: Item {
        id: line
        property string title: ""
        property string detail: ""
        property string amount: ""
        property string ask: qsTr("Confirm")
        property string action: qsTr("Empty")
        property bool first: false
        property bool usable: true
        signal confirmed()
        Layout.fillWidth: true
        implicitHeight: 56
        Rectangle { visible: !line.first; x: 16; width: parent.width - 32; height: 1; color: Theme.border }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 16
            anchors.rightMargin: 12
            spacing: 12
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 1
                Text { Layout.fillWidth: true; text: line.title; elide: Text.ElideRight; color: Theme.text; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 500 }); font.pixelSize: 13 }
                Text { Layout.fillWidth: true; visible: text.length > 0; text: line.detail; textFormat: Text.PlainText; elide: Text.ElideRight; color: Theme.textMuted; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 450 }); font.pixelSize: 11 }
            }
            Text { text: line.amount; color: Theme.text; font.family: Theme.monoFont; font.pixelSize: 12 }
            ConfirmButton { enabled: line.usable; label: line.action; ask: line.ask; onConfirmed: line.confirmed() }
        }
    }

    RowLayout {
        Title { Layout.fillWidth: true; text: page.loading ? qsTr("Measuring…") : qsTr("Caches  ·  %1").arg(page.bytes(page.total)) }
        Text { visible: page.freed > 0; text: qsTr("%1 freed").arg(page.bytes(page.freed)); color: Theme.accent; font.family: Theme.monoFont; font.pixelSize: 12 }
        ActionButton { compact: true; icon: "refresh-cw"; text: qsTr("Measure"); onClicked: page.scan() }
    }
    Card {
        visible: page.caches.length > 0
        Repeater {
            model: page.caches
            delegate: Line {
                required property var modelData
                required property int index
                first: index === 0
                title: modelData.name
                detail: modelData.open.length ? qsTr("Open: close it to empty its cache") : qsTr("%n file, rebuilt when needed|%n files, rebuilt when needed", "", modelData.files)
                amount: page.bytes(modelData.size)
                usable: modelData.open.length === 0
                ask: qsTr("Delete %1?").arg(page.bytes(modelData.size))
                onConfirmed: Saturn.ask("cleaner", "clean", { id: modelData.id, confirm: true })
            }
        }
    }
    Note { visible: !page.loading && page.caches.length === 0; text: qsTr("No known cache takes up space.") }
    Title { visible: page.system.length > 0; text: qsTr("System") }
    Note { visible: page.system.length > 0; text: qsTr("These commands open in a terminal, which asks for your password.") }
    Card {
        visible: page.system.length > 0
        Repeater {
            model: page.system
            delegate: Line {
                required property var modelData
                required property int index
                first: index === 0
                title: modelData.name
                detail: modelData.command + (modelData.detail ? "  ·  " + modelData.detail : "")
                amount: modelData.size > 0 ? page.bytes(modelData.size) : ""
                action: qsTr("Open…")
                ask: qsTr("Open the terminal?")
                onConfirmed: Saturn.ask("cleaner", "system", { id: modelData.id, confirm: true })
            }
        }
    }
}
