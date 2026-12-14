// Language of the extension. Texts are written in English; the catalog of the chosen language
// comes from saturnd (GetTranslations), the same JSON files as the Qt interface
// (saturn/locales/<code>.json). Same rules as saturn/i18n.py: tr for a text (placeholders
// "{name}" filled from an object), trn for "singular|plural" with {n}, N_ to only mark a text.
// A language change rebuilds the extension's surfaces (extension.js): no logout needed.

const ENGLISH = {name: 'English', locale: 'en_US', plural_one: [1], decimal: '.', group: ',', strings: {}};

let current = 'en';
let catalog = ENGLISH;

export function setCatalog(code, data) {
    current = code;
    catalog = {...ENGLISH, ...data, strings: data?.strings ?? {}};
}

export function language() {
    return current;
}

/** BCP 47 tag for Intl and toLocale*String ("fr-FR"). */
export function locale() {
    return catalog.locale.replace('_', '-');
}

export function N_(text) {
    return text;
}

function fill(text, values) {
    return values ? text.replace(/\{([\w:]+)\}/g, (all, name) => name in values ? String(values[name]) : all) : text;
}

export function tr(text, values) {
    return fill(catalog.strings[text] || text, values);
}

export function trn(text, count, values = {}) {
    const forms = (catalog.strings[text] || text).split('|');
    const form = catalog.plural_one.includes(count) || forms.length === 1 ? forms[0] : forms[1];
    return fill(form, {n: number(count), ...values});
}

// -- numbers and units (same output as saturn/i18n.py) -----------------------------------------

export function number(value, decimals) {
    const v = Number(value || 0);
    const digits = decimals ?? (Number.isInteger(v) ? 0 : 1);
    const [whole, fraction] = Math.abs(v).toFixed(digits).split('.');
    const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, catalog.group);
    return (v < 0 ? '-' : '') + grouped + (fraction ? catalog.decimal + fraction : '');
}

export function size(bytes, suffix = '') {
    const units = ['B', 'kB', 'MB', 'GB', 'TB'];
    let v = Number(bytes || 0), i = 0;
    while (Math.abs(v) >= 1000 && i < units.length - 1) {
        v /= 1000;
        i++;
    }
    const decimals = i === 0 || Math.abs(v) >= 100 ? 0 : 1;
    return `${number(v, decimals)} ${tr(units[i])}${suffix}`;
}

export function compact(value) {
    const v = Number(value || 0);
    for (const [scale, unit] of [[1e12, '{n}T'], [1e9, '{n}B'], [1e6, '{n}M'], [1e3, '{n}k']]) {
        if (Math.abs(v) >= scale) {
            const scaled = v / scale;
            return tr(unit, {n: number(scaled, Math.abs(scaled) >= 100 || Number.isInteger(scaled) ? 0 : 1)});
        }
    }
    return number(v, 0);
}

export function ago(seconds) {
    const s = Math.max(0, Number(seconds || 0));
    if (s < 60)
        return tr('just now');
    if (s < 3600)
        return tr('{n} min ago', {n: Math.floor(s / 60)});
    if (s < 86400)
        return tr('{n} h ago', {n: Math.floor(s / 3600)});
    return trn('{n} day ago|{n} days ago', Math.floor(s / 86400));
}

export function duration(seconds) {
    const s = Math.max(0, Math.round(Number(seconds || 0)));
    if (s < 60)
        return tr('{n} s', {n: s});
    if (s < 3600)
        return tr('{n} min', {n: Math.floor(s / 60)});
    const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
    return m ? tr('{h} h {m:02d}', {h, 'm:02d': String(m).padStart(2, '0')}) : tr('{h} h', {h});
}

/** Dates with the language's names: Intl options ({weekday: 'long', day: 'numeric', …}). */
export function date(value, options) {
    return new Date(value).toLocaleDateString(locale(), options);
}

export function time(value) {
    return new Date(value).toLocaleTimeString(locale(), {hour: '2-digit', minute: '2-digit', hourCycle: 'h23'});
}
