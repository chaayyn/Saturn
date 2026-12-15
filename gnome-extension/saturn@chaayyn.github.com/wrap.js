// Where a caption goes to the next line: between words or after a hyphen, never inside a word.
// Plain JavaScript (no St): the tests load it with gjs and the real font.

// A line may start after a space, a hyphen or a slash; anywhere else it splits a word.
const BREAK_AFTER = /[\s\-\u2010/]/u;

// Pango units per pixel (Pango.SCALE), kept here so this file needs no import.
const PANGO_SCALE = 1024;

//: A caption too narrow for a word shrinks by these ratios of its size, in order: half a
//: point at a time for a 9 pt caption, down to 7 pt.
export const SHRINK = [17 / 18, 16 / 18, 15 / 18, 14 / 18];

/**
 * True if a line of `layout` (the Pango.Layout of `text`) starts inside a word, or is wider
 * than the layout (a word too long for it that Pango did not cut).
 *
 * @param {object} layout - Pango.Layout holding `text`
 * @param {string} text - the caption
 */
export function splitsAWord(layout, text) {
    const room = layout.get_width();
    if (room > 0 && layout.get_pixel_extents()[1].width * PANGO_SCALE > room)
        return true;
    // Line starts through an iterator (a copy owned by JavaScript): the LayoutLine objects of
    // get_lines_readonly() belong to Pango and must not be held by the shell's JavaScript.
    const starts = [];
    const lines = layout.get_iter();
    while (lines.next_line())
        starts.push(lines.get_index());
    const bytes = new TextEncoder().encode(text);
    const decoder = new TextDecoder();
    return starts.some(start => {
        const before = [...decoder.decode(bytes.subarray(0, start))];
        const last = before[before.length - 1] ?? '';
        return last !== '' && !BREAK_AFTER.test(last);
    });
}
