import QtQuick
import QtQuick.Layouts

// Écrans branchés : nom personnalisé, méthode de réglage et luminosité de chacun.
ColumnLayout {
    id: page
    readonly property var shownKeys: ["ddc"]  // les noms se règlent ici, pas en liste brute
    readonly property var info: Saturn.state("displays", Saturn.statesRevision)
    readonly property var screens: info.monitors || []
    readonly property string screenKey: screens.map(m => m.id).join("\n")
    readonly property var methods: ({
        backlight: qsTr("Backlight of the built-in screen"),
        ddc: qsTr("DDC/CI: the screen's own backlight"),
        software: qsTr("Software dimming: a dark veil, the screen keeps its brightness"),
        gamma: qsTr("X11 gamma (xrandr): darker colors, the screen keeps its brightness"),
        none: qsTr("Not adjustable here: install ddcutil, or use the desktop settings") })
    spacing: 14

    Component.onCompleted: Saturn.loadState("displays")

    RowLayout {
        Text {
            Layout.fillWidth: true
            text: qsTr("%n screen|%n screens", "", page.screens.length)
            color: Theme.text; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 600 }); font.pixelSize: 15
        }
        ActionButton { compact: true; icon: "refresh-cw"; text: page.info.detecting ? qsTr("Searching…") : qsTr("Reload"); enabled: !page.info.detecting
                       onClicked: Saturn.act("displays", "refresh", {}) }
    }
    Text {
        Layout.fillWidth: true
        visible: !page.info.ddcutil || !!page.info.ddc_error
        text: page.info.ddc_error ? page.info.ddc_error
              : qsTr("To adjust the backlight of external screens, install ddcutil (sudo apt install ddcutil) and add yourself to the i2c group. Without it, Saturn darkens the image.")
        color: page.info.ddc_error ? Theme.danger : Theme.textMuted
        font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
    }
    Card {
        visible: page.screens.length > 0
        padding: 16
        spacing: 14
        Repeater {
            model: page.screenKey ? page.screenKey.split("\n") : []
            delegate: ColumnLayout {
                id: entry
                required property string modelData
                required property int index
                readonly property var screen: page.screens.find(m => m.id === modelData) || ({})
                Layout.fillWidth: true
                spacing: 6
                Rectangle { visible: entry.index > 0; Layout.fillWidth: true; Layout.bottomMargin: 8; implicitHeight: 1; color: Theme.border }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10
                    TextInputField {
                        id: nameField
                        Layout.fillWidth: true
                        font.family: Theme.displayFont
                        placeholderText: entry.screen.default_name || ""
                        text: entry.screen.name !== entry.screen.default_name ? entry.screen.name : ""
                        maximumLength: 40
                        onEditingFinished: if (text !== (entry.screen.name !== entry.screen.default_name ? entry.screen.name : ""))
                            Saturn.act("displays", "rename", { id: entry.modelData, name: text })
                    }
                    Text {
                        text: entry.screen.connector || ""
                        color: Theme.textFaint; font.family: Theme.monoFont; font.pixelSize: 11
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: page.methods[entry.screen.method] || ""
                    color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
                }
                LevelSlider { Layout.fillWidth: true; kind: "monitor"; target: entry.modelData }
            }
        }
    }
}
