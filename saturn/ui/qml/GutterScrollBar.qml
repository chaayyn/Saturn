import QtQuick
import QtQuick.Controls as C

// Barre de défilement verticale toujours visible quand le contenu dépasse, posée dans une
// gouttière : le contenu s'arrête à `gutter` px du bord droit et ne passe jamais dessous.
// Poignée de 10 px, claire, qui s'éclaircit au survol et à la prise (comme sous GNOME).
C.ScrollBar {
    id: bar

    // Place à laisser à droite du contenu : 4 px d'écart et la poignée.
    readonly property int gutter: 14

    orientation: Qt.Vertical
    policy: size < 1 ? C.ScrollBar.AlwaysOn : C.ScrollBar.AlwaysOff
    width: gutter
    leftPadding: 4
    rightPadding: 0
    topPadding: 0
    bottomPadding: 0
    minimumSize: height > 0 ? Math.min(1, 32 / height) : 0
    hoverEnabled: true

    background: Rectangle {
        x: bar.leftPadding
        width: bar.width - bar.leftPadding
        height: bar.height
        radius: 5
        color: Qt.rgba(1, 1, 1, 0.06)
    }

    contentItem: Rectangle {
        implicitWidth: 10
        implicitHeight: 32
        radius: 5
        color: bar.pressed ? Qt.rgba(1, 1, 1, 0.7) : bar.hovered ? Qt.rgba(1, 1, 1, 0.55) : Qt.rgba(1, 1, 1, 0.34)
        Behavior on color { ColorAnimation { duration: Theme.durationFast; easing.type: Easing.OutExpo } }
    }
}
