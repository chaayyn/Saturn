import QtQuick
import QtQuick.Layouts

// Outils et nuancier des dernières couleurs.
ColumnLayout {
    id: section
    signal used()

    spacing: 8
    GridLayout {
        columns: 3
        uniformCellWidths: true
        Layout.fillWidth: true
        RoundTool { visible: Saturn.pickerAvailable; icon: "pipette"; text: qsTr("Picker"); onClicked: { section.used(); Saturn.pickColor() } }
        RoundTool { visible: Saturn.running("capture", Saturn.modulesRevision); icon: "crop"; text: qsTr("Capture"); onClicked: { section.used(); Saturn.runAction("capture", "area") } }
        RoundTool { visible: Saturn.running("capture", Saturn.modulesRevision); icon: "scan-text"; text: qsTr("Text"); onClicked: { section.used(); Saturn.runAction("capture", "text") } }
        RoundTool { visible: Saturn.cleaningAvailable; icon: "sparkles"; text: qsTr("Cleaning"); onClicked: { section.used(); Saturn.startCleaning() } }
        RoundTool { visible: Saturn.running("camera", Saturn.modulesRevision) && Saturn.running("island", Saturn.modulesRevision); icon: "camera"; text: qsTr("Mirror"); onClicked: { section.used(); Saturn.openIsland("camera") } }
        RoundTool { visible: Saturn.scratchpadActive; icon: "note"; text: qsTr("Scratchpad"); onClicked: { section.used(); Saturn.openScratchpad() } }
    }
    Row {
        visible: Saturn.pickerAvailable && Saturn.pickerColors.length > 0
        spacing: 8
        Repeater {
            model: Saturn.pickerColors.slice(0, 9)
            delegate: Rectangle {
                id: swatch
                required property string modelData
                width: 22; height: 22; radius: 11
                color: modelData
                border.width: hover.hovered ? 2 : 1
                border.color: hover.hovered ? Theme.text : Theme.borderStrong
                Accessible.role: Accessible.Button
                Accessible.name: qsTr("Copy %1").arg(modelData)
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: Saturn.copyColor(swatch.modelData) }
            }
        }
    }
}
