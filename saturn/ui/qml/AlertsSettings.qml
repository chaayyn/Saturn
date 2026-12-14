import QtQuick
import QtQuick.Layouts

// Ce qui est mesuré en ce moment, et un essai.
Card {
    id: card
    readonly property var info: Saturn.state("alerts", Saturn.statesRevision)
    readonly property var values: info.values || ({})
    readonly property var rows: [["cpu", qsTr("Processor"), "%", "cpu"], ["temperature", qsTr("Temperature"), "°C", "thermometer"], ["memory", qsTr("Memory"), "%", "memory"], ["disk", qsTr("Free disk"), "%", "disk"], ["battery", qsTr("Battery"), "%", "battery"]]
    Component.onCompleted: Saturn.loadState("alerts")
    Timer { interval: 3000; repeat: true; running: card.visible; onTriggered: Saturn.loadState("alerts") }
    Repeater {
        model: card.rows
        delegate: InfoRow {
            required property var modelData
            required property int index
            first: index === 0
            icon: modelData[3]
            label: modelData[1]
            value: card.values[modelData[0]] === undefined ? qsTr("Not measured") : Math.round(card.values[modelData[0]]) + " " + modelData[2] + ((card.info.active || []).includes(modelData[0]) ? "  ·  " + qsTr("alert") : "")
        }
    }
    ActionButton { Layout.margins: 12; compact: true; icon: "bell-ring"; text: qsTr("Send a test alert"); onClicked: Saturn.act("alerts", "test", {}) }
}
