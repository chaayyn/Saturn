import QtQuick
import QtQuick.Layouts
import "Format.js" as Format

// « Rester éveillé » : interrupteur, durées, « Jusqu'à… », options.
ColumnLayout {
    id: section

    readonly property bool active: Saturn.awakeActive
    readonly property var durations: [[15, "15 min"], [30, "30 min"], [60, "1 h"], [120, "2 h"], [240, "4 h"], [480, "8 h"], [0, "∞"]]
    readonly property bool preset: durations.some(d => d[0] * 60 === Saturn.awakeSeconds)
    property real now: Date.now()
    property bool options: false
    property bool picking: false
    property real target: 0

    spacing: 7

    function pad(v) { return v < 10 ? "0" + v : "" + v }
    function remaining() {
        const s = Math.max(0, Math.round((Saturn.awakeUntil - now) / 1000)), h = Math.floor(s / 3600)
        return (h > 0 ? h + ":" : "") + pad(Math.floor(s % 3600 / 60)) + ":" + pad(s % 60)
    }
    function clock(ms) { return Format.time(ms) }
    function step(minutes) { target = Math.max(Date.now() + 300000, Math.min(Date.now() + 24 * 3600000 - 60000, target + minutes * 60000)) }

    Timer { interval: 1000; repeat: true; triggeredOnStart: true; running: section.active && Saturn.awakeUntil > 0; onTriggered: section.now = Date.now() }

    RowLayout {
        Layout.fillWidth: true
        Text {
            Layout.fillWidth: true
            text: !section.active ? qsTr("The PC follows its power settings")
                  : Saturn.awakeUntil > 0 ? qsTr("Until %1").arg(section.clock(Saturn.awakeUntil)) + "  ·  " + section.remaining() : qsTr("Awake until further notice")
            color: Theme.textMuted
            font.family: Theme.displayFont
            font.variableAxes: ({ "wght": 450 })
            font.pixelSize: 13
            elide: Text.ElideRight
        }
        Toggle { implicitWidth: 50; implicitHeight: 24; label: qsTr("Keep awake"); checked: section.active; busy: Saturn.awakeBusy; onToggled: Saturn.toggleAwake() }
    }
    Repeater {
        model: 2
        delegate: RowLayout {
            id: chips
            required property int index
            Layout.fillWidth: true
            spacing: 4
            Repeater {
                model: chips.index === 0 ? section.durations.slice(0, 4) : section.durations.slice(4)
                delegate: Chip {
                    required property var modelData
                    text: modelData[1]
                    checked: section.active && Saturn.awakeSeconds === modelData[0] * 60
                    onClicked: checked ? Saturn.stopAwake() : Saturn.startAwake(modelData[0])
                }
            }
            Chip {
                visible: chips.index === 1
                icon: "clock"
                text: qsTr("Until…")
                checked: section.active && !section.preset
                onClicked: {
                    section.target = Math.ceil((Date.now() + 3600000) / 900000) * 900000
                    section.picking = !section.picking
                }
            }
        }
    }
    RowLayout {
        visible: section.picking
        Layout.fillWidth: true
        spacing: 4
        Chip { text: "−1 h"; onClicked: section.step(-60) }
        Chip { text: "−15"; onClicked: section.step(-15) }
        Text { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: section.clock(section.target); color: Theme.text; font.family: Theme.monoFont; font.pixelSize: 14; font.weight: Font.DemiBold }
        Chip { text: "+15"; onClicked: section.step(15) }
        Chip { text: "+1 h"; onClicked: section.step(60) }
        Chip { icon: "check"; checked: true; onClicked: { section.picking = false; Saturn.startAwakeSeconds(Math.max(60, Math.round((section.target - Date.now()) / 1000))) } }
    }
    Text {
        Layout.fillWidth: true
        text: Saturn.awakeNotice || qsTr("Click a chip to start. Click again to stop.")
        color: Saturn.awakeNotice ? Theme.danger : Theme.textFaint
        font.family: Theme.displayFont
        font.variableAxes: ({ "wght": 450 })
        font.pixelSize: 11
        wrapMode: Text.WordWrap
    }
    RowLayout {
        spacing: 8
        Icon { name: "chevron-right"; size: 11; tint: Theme.textMuted; rotation: section.options ? 90 : 0; Behavior on rotation { NumberAnimation { duration: Theme.durationBase; easing.type: Easing.OutExpo } } }
        Text { text: qsTr("Options"); color: Theme.textMuted; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 600 }); font.pixelSize: 13 }
        HoverHandler { cursorShape: Qt.PointingHandCursor }
        TapHandler { onTapped: section.options = !section.options }
    }
    SwitchRow {
        visible: section.options
        title: qsTr("Keep screen on")
        subtitle: qsTr("Otherwise only sleep is blocked")
        checked: Saturn.awakeSettings.keep_display_on === true
        onToggled: (value) => Saturn.setModuleSetting("keep_awake", "keep_display_on", value)
    }
    Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: Theme.border }
    SwitchRow {
        title: qsTr("Keep running with lid closed")
        subtitle: qsTr("Applies while “Keep awake” is on")
        checked: Saturn.awakeSettings.prevent_lid_sleep === true
        onToggled: (value) => Saturn.setModuleSetting("keep_awake", "prevent_lid_sleep", value)
    }
}
