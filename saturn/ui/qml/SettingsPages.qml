import QtQuick
import QtQuick.Layouts

// Contenu de la page courante : page d'application ou page d'un module.
ColumnLayout {
    id: pages

    readonly property string page: Saturn.currentPage
    readonly property var module: Saturn.currentModule
    // Modules dont la page a un contenu à eux, au-dessus des réglages.
    readonly property var special: ({ island: "IslandEditor.qml", audio: "AudioSettings.qml", menubar: "MenubarPreview.qml", alerts: "AlertsSettings.qml", snippets: "SnippetsSettings.qml",
        apps: "AppsSettings.qml", cleaner: "CleanerSettings.qml", ports: "PortsSettings.qml", displays: "DisplaysSettings.qml", radial: "RadialSettings.qml" })
    // Une page peut montrer ses réglages en plusieurs volets.
    readonly property var shownKeys: extra.item && extra.item.shownKeys !== undefined ? extra.item.shownKeys : null
    readonly property bool isModule: !page.startsWith("app:")

    spacing: 22

    // -- Extension restée chargée d'une version antérieure ---------------------------------
    Rectangle {
        visible: Saturn.shellOutdated
        Layout.fillWidth: true
        implicitHeight: outdated.implicitHeight + 24
        radius: 12
        color: Qt.rgba(1, 0.62, 0.26, 0.12)
        border.width: 1
        border.color: Qt.rgba(1, 0.62, 0.26, 0.45)
        Text {
            id: outdated
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.margins: 14
            text: qsTr("Saturn was updated. Log out and back in: GNOME keeps the old extension until then.")
            color: Theme.text
            font.family: Theme.displayFont
            font.variableAxes: ({ "wght": 500 })
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
    }

    // -- Général ------------------------------------------------------------------------
    PageHeader {
        visible: pages.page === "app:general"
        title: qsTr("General")
        description: qsTr("Saturn runs in the background. Each feature is set up on its own page and uses nothing while it is off.")
    }
    Card {
        visible: pages.page === "app:general"
        InfoRow { first: true; icon: "cpu"; label: qsTr("Daemon"); value: "saturnd " + Saturn.version }
        InfoRow { icon: "display"; label: qsTr("Desktop"); value: Saturn.desktop + "  ·  " + Saturn.session }
        InfoRow { icon: "grid"; label: qsTr("Active features"); value: Saturn.modules.activeCount + " / " + Saturn.modules.count }
        InfoRow { icon: "disk"; label: qsTr("Data"); value: Saturn.dataFolder }
        // Langue de l'interface : chaque nom est écrit dans sa propre langue, appliquée sans redémarrer.
        Item {
            Layout.fillWidth: true
            implicitHeight: Math.max(42, languageRow.implicitHeight + 16)
            Rectangle { x: 16; width: parent.width - 32; height: 1; color: Theme.border }
            RowLayout {
                id: languageRow
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.leftMargin: 16
                anchors.rightMargin: 16
                anchors.verticalCenter: parent.verticalCenter
                spacing: 12
                Icon { name: "globe"; tint: Theme.accent }
                Text { Layout.fillWidth: true; text: qsTr("Language"); color: Theme.text; font.family: Theme.displayFont; font.variableAxes: ({ "wght": 450 }); font.pixelSize: 13 }
                Repeater {
                    model: Language ? Language.languages : []
                    delegate: ActionButton {
                        required property var modelData
                        text: modelData.name
                        compact: true
                        variant: Language && Language.code === modelData.id ? "primary" : "ghost"
                        onClicked: if (Language.code !== modelData.id) Saturn.setLanguage(modelData.id)
                    }
                }
            }
        }
    }
    RowLayout {
        visible: pages.page === "app:general"
        spacing: 8
        ActionButton { text: qsTr("Open data folder"); compact: true; onClicked: Saturn.openDataFolder() }
        ActionButton { text: qsTr("Choose features"); compact: true; onClicked: Saturn.openPage("app:features") }
    }

    // -- Fonctions ----------------------------------------------------------------------
    readonly property bool onFeatures: page === "app:features"
    property string featureQuery: ""
    readonly property var preview: Saturn.profilePreview
    readonly property var shownFeatures: {
        if (!onFeatures) return []
        const words = featureQuery.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").split(/\s+/).filter(w => w)
        return Saturn.features.filter(f => {
            const text = (f.name + " " + f.description + " " + f.categoryLabel).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
            return words.every(w => text.includes(w))
        })
    }
    onOnFeaturesChanged: if (onFeatures) { Saturn.loadPresets(); featureQuery = "" } else Saturn.cancelProfile()
    // Paquets d'après « binaire (paquet) » : Saturn n'installe rien, il donne la commande.
    function installCommand(missing) {
        const packages = []
        for (const item of missing) {
            const match = /\(([^)]+)\)/.exec(item)
            const name = match ? match[1] : item
            if (/^[a-z0-9.+-]+$/.test(name) && !packages.includes(name)) packages.push(name)
        }
        return packages.length ? "sudo apt install " + packages.join(" ") : ""
    }

    PageHeader {
        visible: pages.onFeatures
        title: qsTr("Features")
        description: qsTr("Turning a feature on installs it: it loads and shows up in the menu and the island. Turning it off unloads it completely; its settings are kept.")
    }
    Card {
        padding: 16
        spacing: 8
        visible: pages.onFeatures
        Text {
            Layout.fillWidth: true
            text: qsTr("Starting profiles")
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 13; font.variableAxes: ({ "wght": 600 })
        }
        Text {
            Layout.fillWidth: true
            text: qsTr("A profile picks the active features. Those that change a behavior (clipboard clearing, Bluetooth on sleep…) stay as you left them.")
            color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
        Flow {
            Layout.fillWidth: true
            spacing: 6
            Repeater {
                model: Saturn.presets
                delegate: Chip {
                    required property var modelData
                    text: modelData.name
                    checked: pages.preview.kind === "preset" && pages.preview.id === modelData.id
                    onClicked: Saturn.previewPreset(modelData.id)
                }
            }
        }
        Text {
            Layout.fillWidth: true
            visible: pages.preview.kind === "preset"
            text: (Saturn.presets.find(p => p.id === pages.preview.id) || {}).description || ""
            color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
    }
    Card {
        padding: 16
        spacing: 8
        visible: pages.onFeatures
        Text {
            Layout.fillWidth: true
            text: qsTr("Settings backup")
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 13; font.variableAxes: ({ "wght": 600 })
        }
        Text {
            Layout.fillWidth: true
            text: qsTr("A JSON file with the active features and changed settings, to keep with your dotfiles. It holds no history, notes or data. From the command line: saturn --export-settings FILE.")
            color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
        RowLayout {
            spacing: 8
            ActionButton { compact: true; icon: "download"; text: qsTr("Export…"); onClicked: Saturn.exportSettings() }
            ActionButton { compact: true; icon: "folder"; text: qsTr("Import…"); onClicked: Saturn.importSettings() }
        }
    }
    // Aperçu d'un profil ou d'un import : rien ne change avant « Appliquer ».
    Card {
        padding: 16
        spacing: 8
        id: previewCard
        visible: pages.onFeatures && pages.preview.kind !== undefined
        readonly property var enable: pages.preview.enable || []
        readonly property var disable: pages.preview.disable || []
        readonly property var skipped: pages.preview.skipped || []
        Text {
            Layout.fillWidth: true
            text: {
                const name = pages.preview.name || "", changes = pages.preview.changes || 0
                if (pages.preview.kind === "import")
                    return changes ? qsTr("Import %1: %n change|Import %1: %n changes", "", changes).arg(name) : qsTr("Import %1: nothing changes").arg(name)
                return changes ? qsTr("Profile %1: %n change|Profile %1: %n changes", "", changes).arg(name) : qsTr("Profile %1: nothing changes").arg(name)
            }
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 13; font.variableAxes: ({ "wght": 600 })
            elide: Text.ElideRight
        }
        Text {
            Layout.fillWidth: true
            visible: previewCard.enable.length > 0
            text: qsTr("Enabled: %1").arg(previewCard.enable.join(", "))
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
        Text {
            Layout.fillWidth: true
            visible: previewCard.disable.length > 0
            text: qsTr("Disabled: %1").arg(previewCard.disable.join(", "))
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
        Text {
            Layout.fillWidth: true
            visible: (pages.preview.settings || 0) > 0
            text: qsTr("%n setting changed|%n settings changed", "", pages.preview.settings || 0)
            color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 11
        }
        Text {
            Layout.fillWidth: true
            visible: previewCard.skipped.length > 0
            text: qsTr("Skipped: %1").arg(previewCard.skipped.slice(0, 6).join(" · ") + (previewCard.skipped.length > 6 ? " · …" : ""))
            color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
        }
        RowLayout {
            spacing: 8
            ConfirmButton { label: qsTr("Apply"); ask: qsTr("Confirm"); enabled: (pages.preview.changes || 0) > 0; onConfirmed: Saturn.confirmProfile() }
            ActionButton { compact: true; text: qsTr("Cancel"); onClicked: Saturn.cancelProfile() }
        }
    }
    TextInputField {
        visible: pages.onFeatures
        Layout.fillWidth: true
        placeholderText: qsTr("Search features")
        font.family: Theme.displayFont
        text: pages.featureQuery
        onTextEdited: pages.featureQuery = text
    }
    Card {
        visible: pages.onFeatures && pages.shownFeatures.length > 0
        Repeater {
            model: pages.shownFeatures
            delegate: ColumnLayout {
                id: feature
                required property var modelData
                required property int index
                readonly property bool newGroup: index === 0 || pages.shownFeatures[index - 1].category !== modelData.category
                readonly property string command: modelData.available ? "" : pages.installCommand(modelData.missing)
                Layout.fillWidth: true
                spacing: 0

                Text {
                    visible: feature.newGroup
                    Layout.fillWidth: true
                    Layout.leftMargin: 16
                    Layout.topMargin: feature.index > 0 ? 14 : 4
                    Layout.bottomMargin: 2
                    text: feature.modelData.categoryLabel.toUpperCase()
                    color: Theme.textFaint; font.family: Theme.monoFont; font.pixelSize: 10; font.letterSpacing: 1
                }
                Item {
                    Layout.fillWidth: true
                    implicitHeight: 58

                    Rectangle { visible: !feature.newGroup; x: 16; width: parent.width - 32; height: 1; color: Theme.border }
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 16
                        anchors.rightMargin: 16
                        spacing: 14
                        Icon {
                            name: feature.modelData.icon
                            size: 18
                            tint: feature.modelData.available ? Theme.accent : Theme.textFaint
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2
                            Text {
                                Layout.fillWidth: true
                                text: feature.modelData.name
                                color: feature.modelData.available ? Theme.text : Theme.textMuted
                                font.family: Theme.displayFont
                                font.pixelSize: 13
                                font.weight: Font.Medium
                                font.variableAxes: ({ "wght": 500 })
                                elide: Text.ElideRight
                            }
                            Text {
                                Layout.fillWidth: true
                                text: feature.modelData.available
                                      ? (feature.modelData.error || feature.modelData.notice || feature.modelData.description)
                                      : qsTr("Missing: %1").arg(feature.modelData.missing.join(", "))
                                color: feature.modelData.error || feature.modelData.notice ? Theme.danger : Theme.textMuted
                                font.family: Theme.displayFont
                                font.variableAxes: ({ "wght": 450 })
                                font.pixelSize: 11
                                elide: Text.ElideRight
                            }
                        }
                        ActionButton {
                            visible: feature.command !== ""
                            compact: true
                            icon: "copy"
                            text: qsTr("Command")
                            onClicked: Saturn.copyText(feature.command)
                        }
                        IconButton {
                            visible: feature.modelData.available
                            icon: "chevron-right"
                            label: qsTr("%1 settings").arg(feature.modelData.name)
                            onClicked: Saturn.openPage(feature.modelData.moduleId)
                        }
                        Toggle {
                            label: feature.modelData.name
                            checked: feature.modelData.isEnabled
                            busy: feature.modelData.pending
                            enabled: feature.modelData.available || feature.modelData.isEnabled
                            onToggled: (value) => Saturn.setModuleEnabled(feature.modelData.moduleId, value)
                        }
                    }
                }
            }
        }
    }
    Text {
        visible: pages.onFeatures && pages.shownFeatures.length === 0
        text: qsTr("No feature matches.")
        color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 12
    }

    // -- Raccourcis clavier ---------------------------------------------------------------
    property string shortcutQuery: ""
    readonly property var shownShortcuts: {
        if (page !== "app:shortcuts")
            return []
        const words = Saturn.foldText(shortcutQuery).split(/\s+/).filter(w => w.length > 0)
        return Saturn.shortcuts.filter(s => {
            const text = Saturn.foldText(s.label + " " + s.moduleName + " " + s.display + " " + s.command)
            return words.every(w => text.includes(w))
        })
    }
    PageHeader {
        visible: pages.page === "app:shortcuts"
        title: qsTr("Keyboard shortcuts")
        description: Saturn.desktop === "gnome"
                     ? qsTr("Active everywhere on GNOME, thanks to the extension. Click a combination to type another one: it applies right away.")
                     : qsTr("Saturn can't set global shortcuts on this desktop: bind these commands in its keyboard settings.")
    }
    TextInputField {
        visible: pages.page === "app:shortcuts"
        Layout.fillWidth: true
        objectName: "shortcutSearch"
        placeholderText: qsTr("Search a shortcut, a feature, a key…")
        text: pages.shortcutQuery
        onTextChanged: pages.shortcutQuery = text
    }
    Card {
        visible: pages.page === "app:shortcuts" && pages.shownShortcuts.length > 0
        Repeater {
            model: pages.shownShortcuts
            delegate: Item {
                id: shortcutRow
                required property var modelData
                required property int index
                readonly property bool newGroup: index === 0 || pages.shownShortcuts[index - 1].module !== modelData.module
                Layout.fillWidth: true
                implicitHeight: shortcutLayout.implicitHeight + 20

                Rectangle { visible: shortcutRow.index > 0; x: 16; width: parent.width - 32; height: 1; color: Theme.border }
                ColumnLayout {
                    id: shortcutLayout
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.margins: 16
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 8
                    RowLayout {
                        visible: shortcutRow.newGroup
                        spacing: 8
                        Icon { name: shortcutRow.modelData.icon; size: 14; tint: Theme.textMuted }
                        Text {
                            text: shortcutRow.modelData.moduleName + (shortcutRow.modelData.enabled ? "" : " · " + qsTr("disabled"))
                            color: Theme.textMuted
                            font.family: Theme.monoFont
                            font.pixelSize: 10
                            font.capitalization: Font.AllUppercase
                            font.letterSpacing: 0.6
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: shortcutRow.modelData.label
                        color: Theme.text
                        font.family: Theme.displayFont
                        font.pixelSize: 13
                        font.variableAxes: ({ "wght": 500 })
                        elide: Text.ElideRight
                    }
                    ShortcutField {
                        Layout.fillWidth: true
                        value: shortcutRow.modelData.value
                        defaultValue: shortcutRow.modelData.defaultValue
                        conflicts: shortcutRow.modelData.conflicts
                        command: shortcutRow.modelData.command
                        onPicked: (accel) => Saturn.setShortcut(shortcutRow.modelData.module, shortcutRow.modelData.key, accel)
                        onResetRequested: Saturn.resetShortcut(shortcutRow.modelData.module, shortcutRow.modelData.key)
                    }
                }
            }
        }
    }
    Text {
        visible: pages.page === "app:shortcuts" && pages.shownShortcuts.length === 0
        text: qsTr("No shortcut matches.")
        color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 12
    }

    // -- À propos -------------------------------------------------------------------------
    ColumnLayout {
        visible: pages.page === "app:about"
        Layout.alignment: Qt.AlignHCenter
        Layout.topMargin: 24
        spacing: 8
        Image { Layout.alignment: Qt.AlignHCenter; Layout.fillWidth: false; source: SaturnIcon; sourceSize.width: 144; sourceSize.height: 144; Layout.preferredWidth: 72; Layout.preferredHeight: 72 }
        Text { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 8; text: "Saturn"; color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 26; font.weight: Font.DemiBold; font.variableAxes: ({ "wght": 650 }); font.letterSpacing: -0.8 }
        Text { Layout.alignment: Qt.AlignHCenter; text: qsTr("Version %1").arg(Saturn.version); color: Theme.textMuted; font.family: Theme.monoFont; font.pixelSize: 11 }
    }
    Card {
        visible: pages.page === "app:about"
        InfoRow { first: true; label: qsTr("License"); value: "GPL-3.0-or-later" }
        InfoRow { label: qsTr("Icons"); value: "Lucide (ISC)" }
        InfoRow { label: qsTr("Fonts"); value: "Space Grotesk, JetBrains Mono (OFL)" }
    }

    // -- Page d'un module -----------------------------------------------------------------
    PageHeader {
        visible: pages.isModule && pages.module.moduleId !== undefined
        title: pages.module.name || ""
        description: pages.module.description || ""
        switchable: true
        checked: pages.module.isEnabled === true
        busy: pages.module.pending === true
        switchEnabled: pages.module.available === true || pages.module.isEnabled === true
        onToggled: (value) => Saturn.setModuleEnabled(pages.module.moduleId, value)
    }
    Rectangle {
        readonly property string message: pages.module.error || pages.module.notice || ""
        visible: pages.isModule && message.length > 0
        Layout.fillWidth: true
        implicitHeight: warning.implicitHeight + 24
        radius: 12
        color: Qt.alpha(Theme.danger, 0.1)
        border.width: 1
        border.color: Qt.alpha(Theme.danger, 0.45)
        Text {
            id: warning
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.margins: 14
            text: parent.message
            color: Theme.text
            font.family: Theme.displayFont
            font.variableAxes: ({ "wght": 450 })
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
    }
    Loader {
        id: extra
        Layout.fillWidth: true
        visible: active
        active: pages.module.status === "running" && pages.special[pages.page] !== undefined
        source: active ? pages.special[pages.page] : ""
    }
    Card {
        visible: pages.isModule && Saturn.settings.count > 0 && (pages.shownKeys === null || pages.shownKeys.length > 0)
        Repeater {
            model: Saturn.settings
            delegate: SettingRow {
                Layout.fillWidth: true
                visible: pages.shownKeys === null || pages.shownKeys.includes(key)
                first: pages.shownKeys === null ? index === 0 : key === pages.shownKeys[0]
            }
        }
    }
}
