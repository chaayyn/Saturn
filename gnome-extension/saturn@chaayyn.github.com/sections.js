// Sections du menu. Chacune construit son contenu, puis se met à jour sans se refaire.

import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import Pango from 'gi://Pango';
import St from 'gi://St';

import {DeviceChips, LevelSlider, MediaCard, MicLevel, Mixer} from './cards.js';
import {MonitorLevels} from './displays.js';
import {AgentsSection} from './agents.js';
import {CalendarSection} from './calendar.js';
import {SystemSection} from './system.js';
import {WindowsSection} from './windows.js';
import {TimerSection} from './timer.js';
import {COLORS, EASE, KeyedChildren, Toggle, button, column, duration, icon, label, row, wrapped} from './ui.js';
import {N_, duration as spell, time, tr} from './i18n.js';

const separator = () => new St.Widget({style_class: 'saturn-separator', x_expand: true});

/** Ligne : texte (et sous-texte) à gauche, commande à droite. */
export function settingRow(title, subtitle, control) {
    const texts = column('', label(title, 'saturn-row-title', {x_expand: true}));
    texts.y_align = Clutter.ActorAlign.CENTER;
    if (subtitle)
        texts.add_child(wrapped(subtitle, 'saturn-row-subtitle'));
    return row('saturn-row', texts, control);
}

/** Icône ronde et libellé dessous. */
export function roundTool(iconName, text, onClicked, {active = false, size = 18} = {}) {
    const disc = new St.Bin({style_class: 'saturn-disc', x_align: Clutter.ActorAlign.CENTER,
        child: icon(iconName, size, active ? COLORS.white : '#c9cacf')});
    const caption = label(text, 'saturn-tool-label', {x_align: Clutter.ActorAlign.CENTER});
    caption.clutter_text.line_wrap = true;
    caption.clutter_text.line_alignment = Pango.Alignment.CENTER;
    const actor = new St.Button({child: column('saturn-tool-box', disc, caption), style_class: 'saturn-tool',
        can_focus: true, track_hover: true, x_expand: true, y_align: Clutter.ActorAlign.START, accessible_name: text});
    const image = disc.get_child();
    actor.setState = (nextIcon, on) => {
        if (actor.shown === `${nextIcon} ${on}`)
            return;
        actor.shown = `${nextIcon} ${on}`;
        image.setIcon(nextIcon, on ? COLORS.white : '#c9cacf');
        if (on)
            actor.add_style_class_name('saturn-tool-active');
        else
            actor.remove_style_class_name('saturn-tool-active');
    };
    actor.setState(iconName, active);
    actor.connect('clicked', () => onClicked());
    actor.caption = caption;
    return actor;
}

// -- rester éveillé --------------------------------------------------------------------------

const DURATIONS = [15, 30, 60, 120, 240, 480, 0];
const AWAKE_HINT = N_('Click a chip to start. Click again to stop.');

class AwakeSection {
    constructor(core) {
        this._core = core;
        this._until = 0;
        this._status = label('', 'saturn-status-text', {x_expand: true});
        this._switch = new Toggle(on => on ? this._start(-1) : this._stop(), {accessible: tr('Stay awake')});
        this._chips = [];
        const rows = [row('saturn-chips'), row('saturn-chips')];
        DURATIONS.forEach((minutes, index) => {
            const chip = button({text: minutes ? spell(minutes * 60) : '∞', styleClass: 'saturn-chip', expand: true},
                () => this._isCurrent(minutes) ? this._stop() : this._start(minutes));
            this._chips.push([minutes, chip]);
            rows[index < 4 ? 0 : 1].add_child(chip);
        });
        this._custom = button({text: tr('Until…'), iconName: 'clock', size: 12, styleClass: 'saturn-chip', expand: true},
            () => this._togglePicker());
        rows[1].add_child(this._custom);
        this._picker = this._buildPicker();
        this._hint = wrapped(tr(AWAKE_HINT), 'saturn-hint');

        this._arrow = icon('chevron-right', 11, COLORS.muted);
        this._arrow.set_pivot_point(0.5, 0.5);
        const header = new St.Button({style_class: 'saturn-disclosure', can_focus: true, x_align: Clutter.ActorAlign.START,
            accessible_name: tr('Options'), child: row('saturn-btn-box', this._arrow, label(tr('Options'), 'saturn-disclosure-label'))});
        header.connect('clicked', () => this._toggleOptions());
        this._display = new Toggle(on => core.setSetting('keep_awake', 'keep_display_on', on),
            {small: true, accessible: tr('Keep the screen on')});
        this._options = column('',
            settingRow(tr('Keep the screen on'), tr('Otherwise only sleep is blocked'), this._display));
        this._options.visible = false;
        this._lid = new Toggle(on => core.setSetting('keep_awake', 'prevent_lid_sleep', on),
            {small: true, accessible: tr('Keep running with lid closed')});

        this.actor = column('saturn-card',
            row('saturn-row', this._status, this._switch), ...rows, this._picker, this._hint, header, this._options,
            separator(), settingRow(tr('Keep running with lid closed'), tr('Applies while “Stay awake” is on'), this._lid));
        this.update();
    }

    get _state() {
        return this._core.state('keep_awake');
    }

    _isCurrent(minutes) {
        return Boolean(this._state.active) && Number(this._state.seconds) === minutes * 60;
    }

    _start(minutes) {
        return this._core.update('keep_awake', 'start', minutes < 0 ? {} : {minutes});
    }

    _stop() {
        return this._core.update('keep_awake', 'stop');
    }

    _toggleOptions() {
        this._options.visible = !this._options.visible;
        this._arrow.ease({rotation_angle_z: this._options.visible ? 90 : 0, duration: 320, mode: EASE});
    }

    // « Jusqu'à… » : une heure des prochaines 24 h, au quart d'heure près.
    _buildPicker() {
        this._time = label('', 'saturn-time', {x_align: Clutter.ActorAlign.CENTER});
        this._time.x_expand = true;
        const small = (text, minutes) => button({text, styleClass: 'saturn-chip saturn-chip-small'},
            () => this._step(minutes));
        const box = row('saturn-chips', small(`−${spell(3600)}`, -60), small('−15', -15), this._time, small('+15', 15),
            small(`+${spell(3600)}`, 60), button({iconName: 'check', size: 13, color: COLORS.white, accessible: tr('Start'),
                styleClass: 'saturn-chip saturn-chip-small saturn-chip-go'}, () => this._startUntil()));
        box.visible = false;
        return box;
    }

    _step(minutes) {
        const now = GLib.DateTime.new_now_local().to_unix();
        this._until = Math.max(now + 300, Math.min(now + 24 * 3600 - 60, this._until + minutes * 60));
        this._time.text = time(this._until * 1000);
    }

    _togglePicker() {
        this._picker.visible = !this._picker.visible;
        if (this._picker.visible) {
            this._until = Math.ceil((Date.now() / 1000 + 3600) / 900) * 900;
            this._step(0);
        }
    }

    _startUntil() {
        this._picker.visible = false;
        this._core.update('keep_awake', 'start', {seconds: Math.max(60, Math.round(this._until - Date.now() / 1000))});
    }

    update() {
        const state = this._state;
        this._switch.state = Boolean(state.active);
        this._lid.state = Boolean(this._core.setting('keep_awake', 'prevent_lid_sleep'));
        this._display.state = Boolean(this._core.setting('keep_awake', 'keep_display_on'));
        let preset = false;
        for (const [minutes, chip] of this._chips) {
            chip.checked = this._isCurrent(minutes);
            preset ||= chip.checked;
        }
        this._custom.checked = Boolean(state.active) && !preset;
        this._hint.text = this._core.modules.get('keep_awake')?.notice || tr(AWAKE_HINT);
        this.tick();
    }

    tick() {
        const {active, until} = this._state;
        if (!active)
            this._status.text = tr('The PC follows its power settings');
        else if (until > 0)
            this._status.text = `${tr('Until {time}', {time: time(until * 1000)})}  ·  ${duration(until - Date.now() / 1000)}`;
        else
            this._status.text = tr('Awake until further notice');
    }
}

// -- presse-papiers -----------------------------------------------------------------------------

const ENTRY_ICONS = {image: 'display', files: 'copy'};

class ClipboardSection {
    constructor(core) {
        this._core = core;
        this._list = column('saturn-list');
        this._buttons = row('saturn-buttons');
        this._snippets = column('saturn-list');
        this._entries = new KeyedChildren(this._snippets, {
            key: snippet => `${snippet.id} ${snippet.title}`,
            create: snippet => {
                const entry = new St.Button({style_class: 'saturn-entry', x_expand: true, can_focus: true,
                    accessible_name: tr('Insert: {title}', {title: snippet.title}), child: row('saturn-entry-box', icon('text-quote', 13, COLORS.faint),
                        label(snippet.title, 'saturn-entry-label', {x_expand: true}), label(snippet.trigger, 'saturn-mono'))});
                entry.connect('clicked', () => this._insert(Number(snippet.id)));
                return entry;
            },
        });
        this.actor = column('saturn-card', this._list, this._buttons, this._snippets);
        this.update('clipboard');
    }

    onEvent(id, event) {
        if (id === 'clipboard' && event === 'history-changed')
            this._load();
    }

    update(id) {
        const snippets = (this._core.state('snippets').snippets ?? []).slice(0, 5);
        this._entries.update(snippets);
        this._snippets.visible = snippets.length > 0;
        if (!['', 'clipboard', 'paste_plain', 'clipboard_clear'].includes(id))
            return;
        const core = this._core;
        this._buttons.destroy_all_children();
        const add = (text, action) => this._buttons.add_child(button({text, expand: true}, action));
        if (core.running('clipboard'))
            add(tr('History'), () => core.open('clipboard'));
        if (core.running('paste_plain'))
            add(tr('Paste plain'), () => core.pastePlain());
        if (core.running('clipboard_clear'))
            add(tr('Empty'), () => core.call('clipboard_clear', 'clear'));
        this._load();
    }

    /** Le menu rend d'abord le clavier à la fenêtre d'avant. */
    _insert(id) {
        this._core.emit('close-surfaces');
        GLib.timeout_add(GLib.PRIORITY_DEFAULT, 250, () => {
            this._core.insertSnippet(id);
            return GLib.SOURCE_REMOVE;
        });
    }

    async _load() {
        if (!this._core.running('clipboard')) {
            this._list.visible = false;
            return;
        }
        const result = await this._core.call('clipboard', 'list', {limit: 5}, true);
        if (!this._list || !result)
            return;
        this._list.visible = true;
        this._list.destroy_all_children();
        if (result.items.length === 0)
            this._list.add_child(label(tr('History is empty'), 'saturn-hint'));
        for (const item of result.items) {
            const entry = new St.Button({style_class: 'saturn-entry', x_expand: true, can_focus: true,
                accessible_name: item.preview || item.kind,
                child: row('saturn-entry-box', icon(ENTRY_ICONS[item.kind] ?? 'paste-text', 13, COLORS.faint),
                    label(item.preview || '—', 'saturn-entry-label', {x_expand: true}))});
            entry.connect('clicked', () => {
                this._core.emit('close-surfaces');
                this._core.call('clipboard', 'copy', {id: Number(item.id)});
            });
            this._list.add_child(entry);
        }
    }

    destroy() {
        this._list = null;
    }
}

// -- outils ----------------------------------------------------------------------------------------

class ToolsSection {
    constructor(core) {
        this._core = core;
        this._grid = column('saturn-tools-rows');
        this._swatches = row('saturn-swatches');
        this.actor = column('saturn-card', this._grid, this._swatches);
        this.update();
    }

    update() {
        const core = this._core;
        const colors = core.state('color_picker').colors ?? [];
        const key = JSON.stringify([['color_picker', 'capture', 'cleaning', 'camera', 'scratchpad', 'island'].map(id => core.running(id)), colors]);
        if (key === this._key)
            return;
        this._key = key;
        this._grid.destroy_all_children();
        const tools = [];
        for (const [id, iconName, text, run] of [
            ['color_picker', 'pipette', tr('Picker'), () => core.pickColor()],
            ['capture', 'crop', tr('Capture'), () => core.call('capture', 'area')],
            ['capture', 'scan-text', tr('Text'), () => core.call('capture', 'text')],
            ['cleaning', 'sparkles', tr('Cleaning'), () => core.startCleaning()],
            ['camera', 'camera', tr('Mirror'), () => core.openIsland('camera')],
            ['scratchpad', 'note', tr('Notepad'), () => core.open('scratchpad')],
        ]) {
            if (core.running(id) && (id !== 'camera' || core.running('island')))
                tools.push(roundTool(iconName, text, run));
        }
        // Trois par rangée, toutes alignées.
        for (let start = 0; start < tools.length; start += 3) {
            const line = row('saturn-tools', ...tools.slice(start, start + 3));
            line.layout_manager.homogeneous = true;
            for (let k = tools.length - start; k < 3 && tools.length > 3; k++)
                line.add_child(new St.Widget({x_expand: true}));
            this._grid.add_child(line);
        }
        this._swatches.destroy_all_children();
        this._swatches.visible = colors.length > 0;
        for (const {hex} of colors.slice(0, 9)) {
            const swatch = new St.Button({style_class: 'saturn-swatch', style: `background-color: ${hex};`,
                can_focus: true, accessible_name: tr('Copy {color}', {color: hex})});
            swatch.connect('clicked', () => core.copyColor(hex));
            this._swatches.add_child(swatch);
        }
    }
}

// -- raccourcis rapides ------------------------------------------------------------------------------

const ARMED_SECONDS = 4;
const QUICK_ICONS = {lock: 'lock', trash: 'trash', eject: 'eject'};

class QuickSection {
    constructor(core) {
        this._core = core;
        this._armedId = 0;
        this._toggles = column('');
        this._buttons = column('saturn-buttons-column');
        this.actor = column('saturn-card', this._toggles, this._buttons);
        this.update('');
    }

    update(id) {
        if (id && id !== 'quick_actions')
            return;
        const key = JSON.stringify(this._core.state('quick_actions'));
        if (key === this._key)
            return;
        this._key = key;
        this._disarm();
        this._toggles.destroy_all_children();
        this._buttons.destroy_all_children();
        const actions = this._core.state('quick_actions').actions ?? [];
        const commands = actions.filter(action => action.kind !== 'toggle');
        for (const action of actions.filter(each => each.kind === 'toggle')) {
            const control = new Toggle(() => this._core.runQuick(action.id), {small: true, accessible: action.label});
            control.state = action.active;
            this._toggles.add_child(settingRow(action.label, '', control));
        }
        let line = null;
        commands.forEach((action, index) => {
            if (index % 2 === 0)
                this._buttons.add_child(line = row('saturn-buttons'));
            line.add_child(this._command(action));
        });
        this._buttons.visible = commands.length > 0;
    }

    _command(action) {
        const count = Number(action.count ?? 0);
        const counted = action.kind === 'danger' || action.id === 'eject';
        const text = counted && count > 0 ? `${action.label}  ${count}` : action.label;
        const actor = button({text, iconName: QUICK_ICONS[action.id], size: 13, color: COLORS.muted, expand: true}, () => {
            if (action.kind === 'danger' && !this._armedId) {
                actor.caption.text = tr('Delete {count}?', {count});
                actor.add_style_class_name('saturn-btn-danger');
                this._armedId = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, ARMED_SECONDS, () => {
                    this._armedId = 0;
                    actor.caption.text = text;
                    actor.remove_style_class_name('saturn-btn-danger');
                    return GLib.SOURCE_REMOVE;
                });
                return;
            }
            this._disarm();
            if (action.id === 'lock')
                this._core.emit('close-surfaces');
            this._core.runQuick(action.id, action.kind === 'danger');
        });
        actor.reactive = !counted || count > 0;
        actor.opacity = actor.reactive ? 255 : 90;
        return actor;
    }

    _disarm() {
        if (this._armedId)
            GLib.source_remove(this._armedId);
        this._armedId = 0;
    }

    destroy() {
        this._disarm();
    }
}

// -- son, écran, système -------------------------------------------------------------------------

/** Bascules de quick_actions à montrer dans une autre section. */
function quickToggles(core, ids) {
    const box = column('');
    let key = null;
    box.sync = () => {
        const actions = ids.map(id => core.quick(id)).filter(each => each);
        if (key === JSON.stringify(actions))
            return;
        key = JSON.stringify(actions);
        box.destroy_all_children();
        for (const action of actions) {
            const control = new Toggle(() => core.runQuick(action.id), {small: true, accessible: action.label});
            control.state = action.active;
            box.add_child(settingRow(action.label, '', control));
        }
    };
    box.sync();
    return box;
}

class SoundSection {
    constructor(core) {
        this._core = core;
        this._volume = new LevelSlider(core, 'volume');
        this._media = new MediaCard(core, {art: 44, styleClass: 'saturn-media saturn-media-compact'});
        this._parts = [new DeviceChips(core, 'output'), new Mixer(core), new MicLevel(core), new DeviceChips(core, 'input')];
        const [outputs, mixer, mic, inputs] = this._parts.map(part => part.actor);
        this._mixer = column('', separator(), mixer);
        this.actor = column('saturn-card', this._volume.actor, outputs, this._media.actor, this._mixer, separator(), mic, inputs);
        core.reload('audio');
        this.update('');
    }

    update() {
        const audio = this._core.state('audio');
        this._volume.update();
        this._media.update();
        this._media.actor.visible = this._core.running('media');
        this._parts.forEach(part => part.update());
        this._mixer.visible = (audio.streams ?? []).length > 0;
    }
}

class DisplaySection {
    constructor(core) {
        this._core = core;
        this._levels = [new LevelSlider(core, 'display'), new LevelSlider(core, 'keyboard')];
        this._monitors = new MonitorLevels(core);
        this._toggles = quickToggles(core, ['dark_theme', 'night_light']);
        this.actor = column('saturn-card', ...this._levels.map(level => level.actor), this._monitors.actor, this._toggles);
        core.reload('brightness');
        core.reload('displays');
    }

    update(id) {
        this._levels.forEach(level => level.update());
        if (!id || id === 'displays')
            this._monitors.update();
        if (!id || id === 'quick_actions')
            this._toggles.sync();
    }
}

/**
 * Dans l'ordre des onglets. Une section s'ajoute ici (mélangeur, calendrier…).
 * `title` est un accesseur : traduit au moment où le menu l'affiche, dans la langue du moment.
 */
export const SECTIONS = [
    {id: 'awake', icon: 'moon', get title() { return tr('Stay awake'); }, modules: ['keep_awake'], Section: AwakeSection},
    {id: 'display', icon: 'sun', get title() { return tr('Display'); }, modules: ['brightness', 'displays'],
        shown: core => ['display', 'keyboard'].some(kind => LevelSlider.available(core, kind)) ||
            MonitorLevels.externals(core).length > 0, Section: DisplaySection},
    {id: 'sound', icon: 'volume', get title() { return tr('Sound'); }, modules: ['audio', 'media'], Section: SoundSection},
    {id: 'system', icon: 'cpu', get title() { return tr('System'); }, modules: ['monitor', 'network', 'sensors'],
        Section: SystemSection},
    {id: 'timer', icon: 'timer', get title() { return tr('Timer'); }, modules: ['timer'], Section: TimerSection},
    {id: 'calendar', icon: 'calendar', get title() { return tr('Calendar'); }, modules: ['calendar'], Section: CalendarSection},
    {id: 'agents', icon: 'agents', get title() { return tr('AI agents'); }, modules: ['agents'],
        shown: core => (core.state('agents').tools ?? []).length > 0, Section: AgentsSection},
    {id: 'clipboard', icon: 'clipboard', get title() { return tr('Clipboard'); },
        modules: ['clipboard', 'paste_plain', 'clipboard_clear', 'snippets'], Section: ClipboardSection},
    {id: 'windows', icon: 'app-window', get title() { return tr('Windows'); }, modules: ['windows'], Section: WindowsSection},
    {id: 'tools', icon: 'wrench', get title() { return tr('Tools'); }, modules: ['color_picker', 'capture', 'cleaning', 'scratchpad', 'camera'],
        Section: ToolsSection},
    {id: 'quick', icon: 'toggles', get title() { return tr('Quick actions'); }, modules: ['quick_actions'], Section: QuickSection},
];
