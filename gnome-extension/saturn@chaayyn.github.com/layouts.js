// Dispositions de fenêtres : géométrie pure, sans rien du Shell.

import {N_} from './i18n.js';

const THIRD = 1 / 3;

/** id → [x, y, largeur, hauteur] en fractions de l'écran, et libellé (à passer par tr()). */
export const LAYOUTS = {
    left: {rect: [0, 0, 0.5, 1], label: N_('Left half')},
    right: {rect: [0.5, 0, 0.5, 1], label: N_('Right half')},
    top: {rect: [0, 0, 1, 0.5], label: N_('Top half')},
    bottom: {rect: [0, 0.5, 1, 0.5], label: N_('Bottom half')},
    'top-left': {rect: [0, 0, 0.5, 0.5], label: N_('Top left quarter')},
    'top-right': {rect: [0.5, 0, 0.5, 0.5], label: N_('Top right quarter')},
    'bottom-left': {rect: [0, 0.5, 0.5, 0.5], label: N_('Bottom left quarter')},
    'bottom-right': {rect: [0.5, 0.5, 0.5, 0.5], label: N_('Bottom right quarter')},
    'third-left': {rect: [0, 0, THIRD, 1], label: N_('Left third')},
    'third-center': {rect: [THIRD, 0, THIRD, 1], label: N_('Center third')},
    'third-right': {rect: [2 * THIRD, 0, THIRD, 1], label: N_('Right third')},
    'two-thirds-left': {rect: [0, 0, 2 * THIRD, 1], label: N_('Left two thirds')},
    'two-thirds-right': {rect: [THIRD, 0, 2 * THIRD, 1], label: N_('Right two thirds')},
    center: {rect: [0.2, 0.12, 0.6, 0.76], label: N_('Center')},
    maximize: {rect: [0, 0, 1, 1], label: N_('Maximize')},
};

/** Le même raccourci, répété, change de largeur. */
export const CYCLES = {
    left: ['left', 'third-left', 'two-thirds-left'],
    right: ['right', 'third-right', 'two-thirds-right'],
};

/** Rectangle en pixels dans la zone de travail, marges comprises. */
export function place(area, [x, y, width, height], gap) {
    const inner = {x: area.x + gap / 2, y: area.y + gap / 2, width: area.width - gap, height: area.height - gap};
    const left = inner.x + x * inner.width + gap / 2;
    const top = inner.y + y * inner.height + gap / 2;
    const right = inner.x + (x + width) * inner.width - gap / 2;
    const bottom = inner.y + (y + height) * inner.height - gap / 2;
    return {x: Math.round(left), y: Math.round(top), width: Math.round(right) - Math.round(left),
        height: Math.round(bottom) - Math.round(top)};
}

/** Disposition suivante du cycle, d'après la dernière appliquée à cette fenêtre. */
export function next(id, last) {
    const cycle = CYCLES[id];
    if (!cycle || !cycle.includes(last))
        return id;
    return cycle[(cycle.indexOf(last) + 1) % cycle.length];
}

/** Zone d'aimantation sous le pointeur, ou `null`. `monitor` : l'écran entier. */
export function snapZone(monitor, px, py, {edge = 8, corner = 140, top = edge} = {}) {
    const x = px - monitor.x;
    const y = py - monitor.y;
    if (x < 0 || y < 0 || x >= monitor.width || y >= monitor.height)
        return null;
    const atLeft = x < edge;
    const atRight = x >= monitor.width - edge;
    if (atLeft || atRight) {
        const side = atLeft ? 'left' : 'right';
        if (y < corner)
            return `top-${side}`;
        return y >= monitor.height - corner ? `bottom-${side}` : side;
    }
    return y < top ? 'maximize' : null;
}
