import QtQuick
import QtQuick.Layouts

// Page « Son » des Réglages : sorties, mélangeur, micro préféré.
ColumnLayout {
    id: page
    // Relu à l'identique, il ne doit rien refaire : comparé par son texte.
    readonly property string audioText: JSON.stringify(Saturn.state("audio", Saturn.statesRevision))
    readonly property var audio: JSON.parse(audioText)
    spacing: 22
    Component.onCompleted: Saturn.loadState("audio")

    component Title: Text { color: Theme.textMuted; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 600 }); font.pixelSize: 12 }
    Text { visible: page.audio.available !== true; text: qsTr("No sound server found."); color: Theme.textMuted; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 450 }); font.pixelSize: 13 }
    Card {
        visible: page.audio.available === true
        padding: 14
        spacing: 8
        Title { text: qsTr("Output") }
        LevelSlider { Layout.fillWidth: true; kind: "volume" }
        DeviceList { Layout.fillWidth: true; kind: "output" }
    }
    Card {
        visible: page.audio.available === true
        padding: 14
        spacing: 8
        Title { text: qsTr("Mixer") }
        MixerList { Layout.fillWidth: true }
    }
    Card {
        visible: (page.audio.inputs || []).length > 0
        padding: 14
        spacing: 8
        Title { text: qsTr("Microphone") }
        LevelSlider { Layout.fillWidth: true; kind: "mic" }
        DeviceList { Layout.fillWidth: true; kind: "input" }
        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: Theme.border }
        Title { text: qsTr("Preferred microphone, used as soon as it's plugged in") }
        Flow {
            Layout.fillWidth: true
            spacing: 6
            Repeater {
                model: [{ id: "", name: "", label: qsTr("None") }].concat(page.audio.inputs || [])
                delegate: Chip { required property var modelData; text: modelData.label; checked: (page.audio.preferred_mic || "") === modelData.name; onClicked: Saturn.act("audio", "prefer_mic", { target: modelData.id }) }
            }
        }
    }
}
