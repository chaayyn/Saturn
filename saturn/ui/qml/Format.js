.pragma library
// Numbers, sizes and times in the interface language. Every function reads Qt.uiLanguage
// (and qsTr), so a binding that calls one is re-evaluated when the language changes.
// Same keys and rules as saturn/i18n.py.

function locale() { return Qt.locale(Qt.uiLanguage) }

// 12,345.5 in English, 12 345,5 in French.
function number(value, decimals) {
    const v = Number(value || 0)
    return v.toLocaleString(locale(), "f", decimals === undefined ? (Number.isInteger(v) ? 0 : 1) : decimals)
}

// "1.5 MB" / "1,5 Mo".
function size(bytes, suffix) {
    const units = [qsTr("B"), qsTr("kB"), qsTr("MB"), qsTr("GB"), qsTr("TB")]
    let v = Number(bytes || 0), i = 0
    while (Math.abs(v) >= 1000 && i < units.length - 1) { v /= 1000; i++ }
    return number(v, i === 0 || Math.abs(v) >= 100 ? 0 : (Math.abs(v) < 10 ? 1 : 0)) + " " + units[i] + (suffix || "")
}

// "1.6M", "2B" / "1,6 M", "2 Md": four characters at most.
function compact(value) {
    const v = Number(value || 0)
    const scales = [[1e12, qsTr("{n}T")], [1e9, qsTr("{n}B")], [1e6, qsTr("{n}M")], [1e3, qsTr("{n}k")]]
    for (const [scale, unit] of scales) {
        if (Math.abs(v) >= scale) {
            const scaled = v / scale
            return unit.replace("{n}", number(scaled, Math.abs(scaled) >= 100 || Number.isInteger(scaled) ? 0 : 1))
        }
    }
    return number(v, 0)
}

// "just now", "5 min ago", "3 h ago", "2 days ago".
function ago(seconds) {
    const s = Math.max(0, Number(seconds || 0))
    if (s < 60) return qsTr("just now")
    if (s < 3600) return qsTr("{n} min ago").replace("{n}", Math.floor(s / 60))
    if (s < 86400) return qsTr("{n} h ago").replace("{n}", Math.floor(s / 3600))
    return qsTr("%n day ago|%n days ago", "", Math.floor(s / 86400))
}

// "45 s", "12 min", "1 h 10".
function duration(seconds) {
    const s = Math.max(0, Math.round(Number(seconds || 0)))
    if (s < 60) return qsTr("{n} s").replace("{n}", s)
    if (s < 3600) return qsTr("{n} min").replace("{n}", Math.floor(s / 60))
    const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60
    return m ? qsTr("{h} h {m:02d}").replace("{h}", h).replace("{m:02d}", String(m).padStart(2, "0"))
             : qsTr("{h} h").replace("{h}", h)
}

// Dates and times with the language's names: Qt formats ("dddd d MMMM", "HH:mm").
function date(value, format) { return new Date(value).toLocaleDateString(locale(), format) }
function time(value, format) { return new Date(value).toLocaleTimeString(locale(), format || "HH:mm") }
