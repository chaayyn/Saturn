import QtQuick
import QtQuick.Layouts

// Éditeur du menu radial : profils, éléments de chaque roue, applis qui choisissent un profil.
ColumnLayout {
    id: page
    property var wheel: ({ profiles: [], apps: [], tools: [], max_items: 8, max_profiles: 12 })
    property int current: 0
    property string adding: "app"
    property string appQuery: ""
    property string ownerQuery: ""
    readonly property var profile: wheel.profiles[current] || ({ name: "", apps: [], items: [] })
    readonly property var kinds: ({ app: qsTr("Application"), file: qsTr("File"), url: qsTr("Link"), keys: qsTr("Shortcut"), tool: qsTr("Tool") })
    spacing: 14

    Component.onCompleted: Saturn.ask("radial", "profiles", {})
    Connections {
        target: Saturn
        function onAnswered(module, action, result) {
            if (module !== "radial" || result.error || !result.profiles) return
            page.wheel = result
            page.current = Math.min(page.current, result.profiles.length - 1)
        }
    }

    // Seuls kind, target et label partent : le reste est recalculé par le démon.
    function bare(profiles) {
        return profiles.map(p => ({ id: p.id, name: p.name, apps: p.apps,
            items: p.items.map(i => { const name = i.custom !== undefined ? i.custom : i.label; return Object.assign({ kind: i.kind, target: i.target }, name ? { label: name } : {}) }) }))
    }
    function save(profiles) { Saturn.ask("radial", "save", { profiles: JSON.stringify(page.bare(profiles)) }) }
    function edit(change) {
        const profiles = JSON.parse(JSON.stringify(page.wheel.profiles))
        change(profiles[page.current], profiles)
        page.save(profiles)
    }
    function addItem(item) { edit(p => p.items.push(item)) }
    function fold(text) { return text.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "") }
    function appName(id) { const a = page.wheel.apps.find(x => x.id === id); return a ? a.name : id }

    component Caption: Text {
        Layout.fillWidth: true
        color: Theme.textMuted; font.family: Theme.displayFont; font.pixelSize: 11; wrapMode: Text.WordWrap
    }
    component Heading: Text {
        Layout.fillWidth: true
        color: Theme.text; font.family: Theme.displayFont; font.pixelSize: 13; font.variableAxes: ({ "wght": 600 })
    }

    Caption {
        text: qsTr("Super + Shift + A opens the wheel around the pointer. Aim at an item and click, or hold Super and release it on the item. Keys 1 to 8 on the keyboard, Tab to switch profiles.")
    }

    // -- profils ------------------------------------------------------------------------
    Flow {
        Layout.fillWidth: true
        spacing: 6
        Repeater {
            model: page.wheel.profiles
            delegate: Chip {
                required property var modelData
                required property int index
                text: modelData.name
                checked: index === page.current
                onClicked: page.current = index
            }
        }
        ActionButton {
            compact: true; icon: "plus"; text: qsTr("Profile")
            visible: page.wheel.profiles.length < page.wheel.max_profiles
            onClicked: {
                const profiles = JSON.parse(JSON.stringify(page.wheel.profiles))
                profiles.push({ name: qsTr("Profile %1").arg(profiles.length + 1), apps: [], items: [] })
                page.current = profiles.length - 1
                page.save(profiles)
            }
        }
    }

    Card {
        padding: 16
        spacing: 10
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            TextInputField {
                id: nameField
                Layout.fillWidth: true
                font.family: Theme.displayFont
                text: page.profile.name
                maximumLength: 40
                onEditingFinished: if (text.trim() && text !== page.profile.name) page.edit(p => p.name = text.trim())
            }
            ConfirmButton {
                visible: page.wheel.profiles.length > 1
                label: qsTr("Delete"); ask: qsTr("Delete?")
                onConfirmed: {
                    const profiles = JSON.parse(JSON.stringify(page.wheel.profiles))
                    profiles.splice(page.current, 1)
                    page.current = 0
                    page.save(profiles)
                }
            }
        }
        Caption {
            text: page.current === 0
                  ? qsTr("Default profile: used when no other profile matches the app in front.")
                  : qsTr("This profile opens when one of these apps is in front:")
        }
        Flow {
            Layout.fillWidth: true
            visible: page.current > 0
            spacing: 6
            Repeater {
                model: page.profile.apps
                delegate: Chip {
                    required property string modelData
                    text: page.appName(modelData) + "  ×"
                    onClicked: page.edit(p => p.apps = p.apps.filter(a => a !== modelData))
                }
            }
        }
        TextInputField {
            Layout.fillWidth: true
            visible: page.current > 0
            font.family: Theme.displayFont
            placeholderText: qsTr("Link an app…")
            text: page.ownerQuery
            onTextEdited: page.ownerQuery = text
        }
        Repeater {
            model: page.current > 0 && page.ownerQuery.trim()
                   ? page.wheel.apps.filter(a => page.fold(a.name).includes(page.fold(page.ownerQuery.trim())) && !page.profile.apps.includes(a.id)).slice(0, 5) : []
            delegate: ActionButton {
                required property var modelData
                compact: true; text: modelData.name
                onClicked: { page.edit(p => p.apps.push(modelData.id)); page.ownerQuery = "" }
            }
        }
    }

    // -- éléments de la roue -------------------------------------------------------------
    Heading { text: qsTr("Wheel · %1 / %2").arg(page.profile.items.length).arg(page.wheel.max_items) }
    Card {
        visible: page.profile.items.length > 0
        Repeater {
            model: page.profile.items
            delegate: Item {
                id: entry
                required property var modelData
                required property int index
                Layout.fillWidth: true
                implicitHeight: 50
                Rectangle { visible: entry.index > 0; x: 16; width: parent.width - 32; height: 1; color: Theme.border }
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 10
                    spacing: 12
                    Text { text: entry.index + 1; color: Theme.textFaint; font.family: Theme.monoFont; font.pixelSize: 11 }
                    Item {
                        implicitWidth: 22; implicitHeight: 22
                        Image { anchors.fill: parent; visible: !!entry.modelData.gicon; sourceSize.width: 44; sourceSize.height: 44
                                source: entry.modelData.gicon ? Saturn.appIcon(entry.modelData.gicon) : "" }
                        Icon { anchors.centerIn: parent; visible: !entry.modelData.gicon; name: entry.modelData.icon || "info"; size: 18
                               tint: entry.modelData.missing ? Theme.danger : Theme.textMuted }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 1
                        Text { Layout.fillWidth: true; text: entry.modelData.label; color: Theme.text; elide: Text.ElideRight
                               font.family: Theme.displayFont; font.pixelSize: 13 }
                        Text { Layout.fillWidth: true; elide: Text.ElideMiddle; font.family: Theme.displayFont; font.pixelSize: 10
                               color: entry.modelData.missing ? Theme.danger : Theme.textFaint
                               text: (page.kinds[entry.modelData.kind] || "") + (entry.modelData.missing ? " · " + qsTr("not found") : "")
                                     + (entry.modelData.kind === "file" || entry.modelData.kind === "url" || entry.modelData.kind === "keys" ? " · " + entry.modelData.target : "") }
                    }
                    IconButton { icon: "chevron-left"; label: qsTr("Earlier"); rotation: 90; enabled: entry.index > 0
                                 onClicked: page.edit(p => p.items.splice(entry.index - 1, 0, p.items.splice(entry.index, 1)[0])) }
                    IconButton { icon: "chevron-right"; label: qsTr("Later"); rotation: 90; enabled: entry.index < page.profile.items.length - 1
                                 onClicked: page.edit(p => p.items.splice(entry.index + 1, 0, p.items.splice(entry.index, 1)[0])) }
                    IconButton { icon: "x"; label: qsTr("Remove"); onClicked: page.edit(p => p.items.splice(entry.index, 1)) }
                }
            }
        }
    }

    // -- ajouter ---------------------------------------------------------------------------
    Card {
        visible: page.profile.items.length < page.wheel.max_items
        padding: 16
        spacing: 10
        Heading { text: qsTr("Add") }
        Flow {
            Layout.fillWidth: true
            spacing: 6
            Repeater {
                model: [["app", qsTr("Application")], ["file", qsTr("File or folder")], ["url", qsTr("Link")], ["keys", qsTr("Keyboard shortcut")], ["tool", qsTr("Tool")]]
                delegate: Chip { required property var modelData; text: modelData[1]; checked: page.adding === modelData[0]; onClicked: page.adding = modelData[0] }
            }
        }
        // Appli
        TextInputField {
            Layout.fillWidth: true
            visible: page.adding === "app"
            font.family: Theme.displayFont
            placeholderText: qsTr("Search apps")
            text: page.appQuery
            onTextEdited: page.appQuery = text
        }
        Flow {
            Layout.fillWidth: true
            visible: page.adding === "app"
            spacing: 6
            Repeater {
                model: page.adding === "app" && page.appQuery.trim()
                       ? page.wheel.apps.filter(a => page.fold(a.name).includes(page.fold(page.appQuery.trim()))).slice(0, 8) : []
                delegate: ActionButton {
                    required property var modelData
                    compact: true; text: modelData.name
                    onClicked: { page.addItem({ kind: "app", target: modelData.id }); page.appQuery = "" }
                }
            }
        }
        // Fichier ou dossier
        RowLayout {
            visible: page.adding === "file"
            spacing: 8
            ActionButton { compact: true; icon: "file"; text: qsTr("File…"); onClicked: { const f = Saturn.pickPath(false); if (f) page.addItem({ kind: "file", target: f }) } }
            ActionButton { compact: true; icon: "folder"; text: qsTr("Folder…"); onClicked: { const f = Saturn.pickPath(true); if (f) page.addItem({ kind: "file", target: f }) } }
        }
        // Lien ou raccourci
        RowLayout {
            Layout.fillWidth: true
            visible: page.adding === "url" || page.adding === "keys"
            spacing: 8
            TextInputField {
                id: target
                Layout.fillWidth: true
                placeholderText: page.adding === "url" ? "https://…" : "<Control><Shift>t"
            }
            TextInputField {
                id: caption
                Layout.preferredWidth: 160
                font.family: Theme.displayFont
                placeholderText: qsTr("Name (optional)")
                maximumLength: 40
            }
            ActionButton {
                compact: true; variant: "primary"; text: qsTr("Add"); enabled: target.text.trim().length > 0
                onClicked: {
                    page.addItem(Object.assign({ kind: page.adding, target: target.text.trim() }, caption.text.trim() ? { label: caption.text.trim() } : {}))
                    target.text = ""; caption.text = ""
                }
            }
        }
        Caption {
            visible: page.adding === "keys"
            text: qsTr("Typed into the app in front, as if from the keyboard. Modifiers: <Control>, <Shift>, <Alt>, <Super>. Keys: letters, digits, F1 to F12, Return, Tab, Left…")
        }
        // Outil de Saturn
        Flow {
            Layout.fillWidth: true
            visible: page.adding === "tool"
            spacing: 6
            Repeater {
                model: page.adding === "tool" ? page.wheel.tools : []
                delegate: ActionButton {
                    required property var modelData
                    compact: true; icon: modelData.icon; text: modelData.label
                    onClicked: page.addItem({ kind: "tool", target: modelData.id })
                }
            }
        }
    }

    RowLayout {
        Item { Layout.fillWidth: true }
        ConfirmButton { label: qsTr("Restore the original wheel"); ask: qsTr("Replace everything?"); onConfirmed: { page.current = 0; Saturn.ask("radial", "reset", {}) } }
    }
}
