import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as C
import "Format.js" as Format

// Volet « Agents IA » de l'îlot : période, une carte par outil, dépenses, activité, tendance.
// Les Repeater ne suivent que des listes d'identifiants et des nombres : relus à l'identique,
// ils ne refont rien, et le défilement reste en place.
ColumnLayout {
    id: dash
    property string period: "today"
    property bool menuOpen: false
    property real now: Date.now() / 1000
    property int beats: 0
    readonly property var periods: [["today", qsTr("Today")], ["week", qsTr("7 days")], ["month", qsTr("30 days")]]
    readonly property string periodName: periods.find(p => p[0] === period)[1]
    readonly property string infoText: JSON.stringify(Saturn.state("agents", Saturn.statesRevision))
    readonly property var info: JSON.parse(infoText)
    readonly property var tools: info.tools || []
    // Un outil installé mais jamais utilisé n'apprend rien.
    readonly property var used: tools.filter(t => (t.sessions || []).length || (t.limits || []).length || (t.periods && t.periods.month.messages))
    readonly property var active: tools.filter(t => t.last_active > 0 || t.busy > 0).sort((a, b) => b.busy - a.busy || b.last_active - a.last_active)
    readonly property var spend: info.spend ? info.spend[period] : null
    readonly property var bars: info.trend ? (info.trend[period] || []) : []
    readonly property string cardsText: JSON.stringify(used.map(t => t.id).concat(spend ? ["$spend"] : []))
    readonly property string activeText: JSON.stringify(active.map(t => t.id))
    readonly property int cardWidth: Math.max(0, Math.floor((content.width - 10) / 2))
    spacing: 10

    function tool(id) { return tools.find(t => t.id === id) || null }
    function tokens(value) { return Format.compact(value) }
    function money(value) { return "$" + Format.number(value, 2) }
    function ago(unix) {
        if (!unix) return qsTr("never")
        return Format.ago(now - unix)
    }
    function countdown(unix) {
        const s = Math.max(0, unix - now), h = Math.floor(s / 3600)
        return h >= 48 ? qsTr("%1 d %2h").arg(Math.floor(h / 24)).arg(h % 24) : Format.duration(s)
    }
    // L'icône de l'appli installée, lue dans le thème d'icônes.
    function iconOf(t) {
        for (const name of (t && t.icons) || []) {
            const url = Saturn.appIcon(name)
            if (url) return url
        }
        return ""
    }
    function weekLimit(t) {
        const limits = (t && t.limits) || []
        return limits.find(l => l.label === qsTr("Week")) || limits[0] || null
    }

    Component.onCompleted: Saturn.loadState("agents")
    Timer { interval: 1000; repeat: true; running: dash.visible; onTriggered: { dash.now = Date.now() / 1000; if (++dash.beats % 10 === 0) Saturn.loadState("agents") } }

    component Label: Text {
        property int size: 12
        property int weight: 450
        color: Theme.textMuted
        textFormat: Text.PlainText
        elide: Text.ElideRight
        font.family: Theme.displayFont
        font.variableAxes: ({ "wght": weight })
        font.pixelSize: size
    }
    component DashCard: Rectangle {
        id: box
        default property alias body: inner.data
        property string title: ""
        property string iconName: ""
        property string image: ""
        property alias trailing: trail.data
        implicitHeight: inner.implicitHeight + 30
        radius: 18
        color: "#141518"
        border.color: Qt.rgba(1, 1, 1, 0.09)
        ColumnLayout {
            id: inner
            x: 16; y: 14
            width: box.width - 32
            spacing: 7
            RowLayout {
                Layout.fillWidth: true
                spacing: 9
                Image { visible: box.image !== ""; source: box.image; Layout.preferredWidth: 18; Layout.preferredHeight: 18; sourceSize.width: 36; sourceSize.height: 36 }
                Icon { visible: box.image === "" && box.iconName !== ""; name: box.iconName; tint: Theme.textMuted; size: 16 }
                Label { Layout.fillWidth: true; text: box.title; color: "#FFFFFF"; size: 14; weight: 700 }
                Item { id: trail; implicitWidth: childrenRect.width; implicitHeight: childrenRect.height }
            }
        }
    }
    component Bar: Rectangle {
        property real value: 0
        Layout.fillWidth: true
        implicitHeight: 8
        radius: 4
        color: Qt.rgba(1, 1, 1, 0.09)
        Rectangle { height: parent.height; radius: 4; width: parent.width * Math.max(0, Math.min(1, parent.value)); color: Theme.accent
            Behavior on width { NumberAnimation { duration: 450; easing.type: Easing.OutExpo } } }
    }

    // -- période ----------------------------------------------------------------------------
    Rectangle {
        implicitWidth: choice.implicitWidth + 16
        implicitHeight: 30
        radius: 10
        color: chooser.containsMouse ? Qt.rgba(1, 1, 1, 0.08) : "transparent"
        Accessible.role: Accessible.Button
        Accessible.name: qsTr("Period")
        Row {
            id: choice
            x: 8; anchors.verticalCenter: parent.verticalCenter
            spacing: 6
            Label { text: dash.periodName; color: "#FFFFFF"; size: 16; weight: 600 }
            Icon { name: "chevron-down"; size: 14; anchors.verticalCenter: parent.verticalCenter }
        }
        MouseArea { id: chooser; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: dash.menuOpen = !dash.menuOpen }
    }
    RowLayout {
        visible: dash.menuOpen
        spacing: 6
        Repeater {
            model: dash.periods
            delegate: Chip { required property var modelData; Layout.fillWidth: false; text: modelData[1]; checked: dash.period === modelData[0]; onClicked: { dash.period = modelData[0]; dash.menuOpen = false } }
        }
    }

    C.ScrollView {
        id: scroller
        Layout.fillWidth: true
        Layout.preferredHeight: Math.min(content.implicitHeight, 448)
        contentWidth: availableWidth
        clip: true
        C.ScrollBar.horizontal.policy: C.ScrollBar.AlwaysOff
        // Une barre fournie au ScrollView perd le placement que le style donne à la sienne.
        C.ScrollBar.vertical: GutterScrollBar {
            id: dashBar
            parent: scroller
            x: scroller.mirrored ? 0 : scroller.width - width
            y: scroller.topPadding
            height: scroller.availableHeight
        }

        // Le contenu s'arrête avant la gouttière de la barre.
        ColumnLayout {
            id: content
            width: Math.max(0, scroller.availableWidth - dashBar.gutter)
            spacing: 10

            Flow {
                Layout.fillWidth: true
                spacing: 10
                Repeater {
                    id: cardRepeater
                    model: JSON.parse(dash.cardsText)
                    delegate: Loader {
                        id: slot
                        required property string modelData
                        required property int index
                        readonly property bool alone: index === cardRepeater.count - 1 && index % 2 === 0
                        readonly property var partner: alone ? null : cardRepeater.itemAt(index % 2 ? index - 1 : index + 1)
                        readonly property real natural: item ? item.implicitHeight : 0
                        width: alone ? content.width : dash.cardWidth
                        // Deux cartes côte à côte ont la même hauteur.
                        height: Math.max(natural, partner ? partner.natural : 0)
                        sourceComponent: modelData === "$spend" ? spendCard : toolCard
                        onLoaded: if (modelData !== "$spend") item.toolId = modelData
                    }
                }
            }

            DashCard {
                Layout.fillWidth: true
                visible: dash.active.length > 0
                title: qsTr("Running")
                iconName: "activity"
                Repeater {
                    model: JSON.parse(dash.activeText)
                    delegate: RowLayout {
                        id: line
                        required property string modelData
                        readonly property var t: dash.tool(modelData)
                        Layout.fillWidth: true
                        Layout.minimumHeight: 28
                        spacing: 10
                        readonly property string image: dash.iconOf(t)
                        Image { visible: line.image !== ""; source: line.image; Layout.preferredWidth: 15; Layout.preferredHeight: 15; sourceSize.width: 30; sourceSize.height: 30 }
                        Icon { visible: line.image === ""; name: "agents"; tint: Theme.textMuted; size: 15 }
                        Label { Layout.fillWidth: true; text: line.t ? line.t.name : ""; color: "#FFFFFF"; size: 13; weight: 600 }
                        Label { text: line.t && line.t.busy > 0 ? qsTr("%1 running").arg(line.t.busy) : dash.ago(line.t ? line.t.last_active : 0); color: line.t && line.t.busy > 0 ? "#7FB0FF" : Theme.textFaint; size: 12 }
                    }
                }
            }

            DashCard {
                id: trend
                Layout.fillWidth: true
                visible: dash.bars.length > 0 && dash.spend !== null
                title: qsTr("Trend")
                iconName: "chart-column"
                readonly property bool byCost: dash.bars.some(b => b.cost > 0)
                readonly property real peak: Math.max(0, ...dash.bars.map(b => byCost ? b.cost : b.tokens))
                trailing: Label { text: dash.periodName + " · " + dash.money(dash.spend ? dash.spend.cost : 0); size: 12 }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 6
                    Layout.preferredHeight: 92
                    spacing: 4
                    Repeater {
                        model: dash.bars.length
                        delegate: Item {
                            required property int index
                            readonly property var bar: dash.bars[index]
                            readonly property real value: bar ? (trend.byCost ? bar.cost : bar.tokens) : 0
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            Rectangle {
                                anchors.bottom: parent.bottom
                                anchors.horizontalCenter: parent.horizontalCenter
                                width: Math.max(6, parent.width)
                                height: trend.peak > 0 ? Math.max(parent.value > 0 ? 3 : 0, Math.round(parent.value / trend.peak * parent.height)) : 0
                                radius: 4
                                color: Theme.accent
                                Behavior on height { NumberAnimation { duration: 450; easing.type: Easing.OutExpo } }
                            }
                        }
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 4
                    Repeater {
                        model: dash.bars.length
                        delegate: Label {
                            required property int index
                            readonly property var date: new Date((dash.bars[index] ? dash.bars[index].start : 0) * 1000)
                            Layout.fillWidth: true
                            horizontalAlignment: Text.AlignHCenter
                            elide: Text.ElideNone
                            font.family: Theme.monoFont
                            size: 10
                            color: Theme.textFaint
                            text: dash.bars.length === 24 ? (index % 6 === 0 ? index + "h" : "")
                                : dash.bars.length === 7 ? Format.date(date, "ddd")
                                : (index % 5 === 4 || index === 0 ? Format.date(date, qsTr("M/d")) : "")
                        }
                    }
                }
            }

            Label { visible: dash.tools.length === 0; text: qsTr("No AI agents found on this computer"); color: Theme.textFaint }
        }
    }

    Component {
        id: toolCard
        DashCard {
            id: card
            property string toolId: ""
            readonly property var t: dash.tool(toolId)
            readonly property var limit: dash.weekLimit(t)
            readonly property var total: t && t.periods ? t.periods[dash.period] : null
            title: t ? t.name : ""
            image: dash.iconOf(t)
            iconName: "agents"
            trailing: Rectangle {
                visible: card.t && card.t.plan
                implicitWidth: plan.implicitWidth + 16
                implicitHeight: 20
                radius: 10
                color: Qt.rgba(0.2, 0.47, 0.96, 0.18)
                Label { id: plan; anchors.centerIn: parent; text: card.t ? card.t.plan : ""; color: "#7FB0FF"; size: 11; weight: 700 }
            }
            ColumnLayout {
                Layout.fillWidth: true
                visible: card.limit !== null
                spacing: 5
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 6
                    Label { text: card.limit ? card.limit.label : "" }
                    Icon { name: "refresh-cw"; tint: Theme.textFaint; size: 11 }
                    Label { Layout.fillWidth: true; text: card.limit && card.limit.resets > dash.now ? dash.countdown(card.limit.resets) : ""; color: Theme.textFaint }
                    Label { text: card.limit ? qsTr("%1% left").arg(Math.round(Math.max(0, 100 - card.limit.percent))) : ""; color: "#D6D7DB"; size: 14; weight: 700 }
                }
                Bar { value: card.limit ? Math.max(0, 100 - card.limit.percent) / 100 : 0 }
            }
            ColumnLayout {
                Layout.fillWidth: true
                visible: card.limit === null
                spacing: 3
                Label { text: qsTr("%1 tokens").arg(dash.tokens(card.total ? card.total.tokens : 0)); color: "#FFFFFF"; size: 21; weight: 650 }
                Label { text: qsTr("%n reply|%n replies", "", card.total ? card.total.messages : 0) }
                Label { Layout.fillWidth: true; text: qsTr("Limit not available locally"); color: Theme.textFaint }
            }
            Label {
                Layout.fillWidth: true
                color: Theme.textFaint
                // Sans limite lue, la date est celle de la dernière réponse de l'outil.
                text: (card.limit ? qsTr("Updated %1") : qsTr("Last reply %1")).arg(dash.ago(card.t ? card.t.updated : 0))
            }
        }
    }

    Component {
        id: spendCard
        DashCard {
            id: money
            readonly property var s: dash.spend || ({ cost: 0, tokens: 0, input: 0, cache: 0, unpriced: [] })
            readonly property real share: s.cache + s.input > 0 ? s.cache / (s.cache + s.input) : 0
            readonly property var date: (dash.info.prices_date || "").split("-")
            title: qsTr("Spending")
            iconName: "coins"
            RowLayout {
                spacing: 8
                Label { text: dash.money(money.s.cost); color: "#FFFFFF"; size: 32; weight: 700; elide: Text.ElideNone }
                Label { Layout.alignment: Qt.AlignBottom; Layout.bottomMargin: 6; text: qsTr("estimated API value") }
            }
            Bar { value: money.share }
            Label { Layout.fillWidth: true; text: qsTr("%1 tokens · %2% from cache").arg(dash.tokens(money.s.tokens)).arg(Math.round(money.share * 100)) }
            Label {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                elide: Text.ElideNone
                color: Theme.textFaint
                text: qsTr("Estimate at public prices of %1, not a bill.").arg(Format.date(new Date(Number(money.date[0]), Number(money.date[1]) - 1, Number(money.date[2])), qsTr("MM/dd/yyyy")))
                    + ((money.s.unpriced || []).length ? " " + qsTr("%1 not priced.").arg(money.s.unpriced.join(", ")) : "")
            }
        }
    }
}
