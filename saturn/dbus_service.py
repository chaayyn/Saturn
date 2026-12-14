"""API D-Bus du démon (bus de session), implémentée avec Gio.

Exemples avec ``gdbus`` ::

    gdbus call --session -d org.saturn.Daemon -o /org/saturn/Daemon \\
        -m org.saturn.Daemon1.ListModules
    gdbus call --session -d org.saturn.Daemon -o /org/saturn/Daemon \\
        -m org.saturn.Daemon1.SetModuleEnabled clean_url false
"""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
from collections.abc import Callable, Mapping
from typing import Any

from gi.repository import Gio, GLib

from saturn import BUS_NAME, INTERFACE, OBJECT_PATH, __version__, i18n, profiles
from saturn.desktop import Environment
from saturn.errors import SaturnError
from saturn.manager import ModuleManager, ModuleState
from saturn.settings import Setting
from saturn.variant import to_variant, vardict  # noqa: F401  (réexportés)

log = logging.getLogger(__name__)

INTROSPECTION_XML = f"""
<node>
  <interface name="{INTERFACE}">
    <!-- Detected desktop and session type: desktop, family, session, raw_desktop. -->
    <method name="GetEnvironment">
      <arg name="environment" type="a{{sv}}" direction="out"/>
    </method>
    <!-- Each entry: id, name, description, category, enabled, running,
         available, missing (as), error, actions (as). -->
    <!-- Stops the daemon. -->
    <method name="Quit"/>
    <method name="ListModules">
      <arg name="modules" type="aa{{sv}}" direction="out"/>
    </method>
    <method name="GetModule">
      <arg name="id" type="s" direction="in"/>
      <arg name="module" type="a{{sv}}" direction="out"/>
    </method>
    <method name="SetModuleEnabled">
      <arg name="id" type="s" direction="in"/>
      <arg name="enabled" type="b" direction="in"/>
      <arg name="module" type="a{{sv}}" direction="out"/>
    </method>
    <!-- Each entry: key, type, signature, label, description, default,
         and depending on the type choices, minimum, maximum. -->
    <method name="GetSettingsSchema">
      <arg name="id" type="s" direction="in"/>
      <arg name="schema" type="aa{{sv}}" direction="out"/>
    </method>
    <method name="GetSettings">
      <arg name="id" type="s" direction="in"/>
      <arg name="settings" type="a{{sv}}" direction="out"/>
    </method>
    <method name="SetSetting">
      <arg name="id" type="s" direction="in"/>
      <arg name="key" type="s" direction="in"/>
      <arg name="value" type="v" direction="in"/>
    </method>
    <method name="ResetSetting">
      <arg name="id" type="s" direction="in"/>
      <arg name="key" type="s" direction="in"/>
    </method>
    <method name="CallAction">
      <arg name="id" type="s" direction="in"/>
      <arg name="action" type="s" direction="in"/>
      <arg name="params" type="a{{sv}}" direction="in"/>
      <arg name="result" type="a{{sv}}" direction="out"/>
    </method>
    <!-- Starting presets: id, name, description, modules (as). -->
    <method name="ListPresets">
      <arg name="presets" type="aa{{sv}}" direction="out"/>
    </method>
    <!-- apply=false: only what would change (enable, disable, settings, skipped, changes). -->
    <method name="ApplyPreset">
      <arg name="id" type="s" direction="in"/>
      <arg name="apply" type="b" direction="in"/>
      <arg name="summary" type="a{{sv}}" direction="out"/>
    </method>
    <!-- Enabled features and changed settings, as JSON. -->
    <method name="ExportSettings">
      <arg name="json" type="s" direction="out"/>
    </method>
    <method name="ImportSettings">
      <arg name="json" type="s" direction="in"/>
      <arg name="apply" type="b" direction="in"/>
      <arg name="summary" type="a{{sv}}" direction="out"/>
    </method>
    <!-- Interface language: current code and the available ones (id, name). -->
    <method name="GetLanguage">
      <arg name="language" type="s" direction="out"/>
      <arg name="languages" type="aa{{sv}}" direction="out"/>
    </method>
    <method name="SetLanguage">
      <arg name="language" type="s" direction="in"/>
    </method>
    <!-- Catalog of a language, in JSON (name, locale, plural_one, decimal, group, strings). -->
    <method name="GetTranslations">
      <arg name="language" type="s" direction="in"/>
      <arg name="json" type="s" direction="out"/>
    </method>
    <property name="Version" type="s" access="read"/>
    <signal name="ModuleStateChanged">
      <arg name="id" type="s"/>
      <arg name="module" type="a{{sv}}"/>
    </signal>
    <signal name="SettingChanged">
      <arg name="id" type="s"/>
      <arg name="key" type="s"/>
      <arg name="value" type="v"/>
    </signal>
    <signal name="LanguageChanged">
      <arg name="language" type="s"/>
    </signal>
    <signal name="ModuleEvent">
      <arg name="id" type="s"/>
      <arg name="event" type="s"/>
      <arg name="data" type="a{{sv}}"/>
    </signal>
  </interface>
</node>
"""

class BusNameTakenError(RuntimeError):
    """Une autre instance possède déjà le nom, ou le bus est injoignable."""


def setting_variant(setting: Setting, value: Any) -> GLib.Variant:
    return GLib.Variant(setting.dbus_signature, value)


class DBusService:
    def __init__(self, manager: ModuleManager, env: Environment, *, replace: bool = False) -> None:
        self.manager = manager
        self.env = env
        self.replace = replace
        #: Appelé si une autre instance lancée avec ``--replace`` prend le nom.
        self.on_name_lost: Callable[[], None] | None = None
        #: Appelé par la méthode ``Quit``.
        self.on_quit: Callable[[], None] | None = None
        self._connection: Gio.DBusConnection | None = None
        self._owner_id = 0
        self._registration_id = 0
        self._tasks: set[asyncio.Future[Any]] = set()
        self._interface = Gio.DBusNodeInfo.new_for_xml(INTROSPECTION_XML).lookup_interface(
            INTERFACE
        )
        self._methods: dict[str, Callable[..., Any]] = {
            "GetEnvironment": self._get_environment,
            "Quit": self._quit,
            "ListModules": self._list_modules,
            "GetModule": self._get_module,
            "SetModuleEnabled": self._set_module_enabled,
            "GetSettingsSchema": self._get_settings_schema,
            "GetSettings": self._get_settings,
            "SetSetting": self._set_setting,
            "ResetSetting": self._reset_setting,
            "CallAction": self._call_action,
            "ListPresets": lambda: ([vardict(p) for p in profiles.presets(self.manager)],),
            "ApplyPreset": self._apply_preset,
            "ExportSettings": lambda: (profiles.export_settings(self.manager),),
            "ImportSettings": self._import_settings,
            "GetLanguage": lambda: (self.manager.language, [vardict(lang) for lang in i18n.available()]),
            "SetLanguage": lambda code: None if self.manager.set_language(code) else None,
            "GetTranslations": lambda code: (json.dumps(i18n.catalog(code if i18n.is_available(code) else i18n.DEFAULT),
                                                        ensure_ascii=False),),
        }

    # -- cycle de vie --------------------------------------------------------------

    @property
    def connection(self) -> Gio.DBusConnection | None:
        return self._connection

    async def start(self, bus_type: Gio.BusType = Gio.BusType.SESSION) -> None:
        """Prend le nom sur le bus. Lève :class:`BusNameTakenError` en cas d'échec."""
        loop = asyncio.get_running_loop()
        acquired: asyncio.Future[None] = loop.create_future()

        def on_bus_acquired(connection: Gio.DBusConnection, _name: str) -> None:
            self._connection = connection
            self._registration_id = connection.register_object(
                OBJECT_PATH, self._interface, self._on_method_call, self._on_get_property, None
            )

        def on_name_acquired(_connection: Gio.DBusConnection, name: str) -> None:
            log.info("Nom D-Bus acquis : %s", name)
            if not acquired.done():
                acquired.set_result(None)

        def on_name_lost(connection: Gio.DBusConnection | None, name: str) -> None:
            if not acquired.done():
                reason = (
                    "session bus unreachable"
                    if connection is None
                    else "another instance is already running (restart with --replace)"
                )
                acquired.set_exception(BusNameTakenError(f"Could not own {name}: {reason}"))
                return
            if connection is None or connection.is_closed():
                log.warning("Lost the connection to the session bus")
            else:
                log.warning("Lost the D-Bus name %s (replaced by another instance)", name)
            if self.on_name_lost is not None:
                self.on_name_lost()

        flags = Gio.BusNameOwnerFlags.DO_NOT_QUEUE | Gio.BusNameOwnerFlags.ALLOW_REPLACEMENT
        if self.replace:
            flags |= Gio.BusNameOwnerFlags.REPLACE
        self._owner_id = Gio.bus_own_name(
            bus_type, BUS_NAME, flags, on_bus_acquired, on_name_acquired, on_name_lost
        )
        try:
            await acquired
        except BaseException:
            self.stop()
            raise

        self.manager.state_listeners.append(self._emit_state_changed)
        self.manager.setting_listeners.append(self._emit_setting_changed)
        self.manager.event_listeners.append(self._emit_module_event)
        self.manager.language_listeners.append(self._emit_language_changed)

    def stop(self) -> None:
        for listeners, callback in (
            (self.manager.state_listeners, self._emit_state_changed),
            (self.manager.setting_listeners, self._emit_setting_changed),
            (self.manager.event_listeners, self._emit_module_event),
            (self.manager.language_listeners, self._emit_language_changed),
        ):
            if callback in listeners:
                listeners.remove(callback)
        for task in list(self._tasks):
            task.cancel()
        if self._connection is not None and self._registration_id:
            self._connection.unregister_object(self._registration_id)
            self._registration_id = 0
        if self._owner_id:
            Gio.bus_unown_name(self._owner_id)
            self._owner_id = 0
        self._connection = None

    # -- méthodes --------------------------------------------------------------------

    def _quit(self) -> None:
        # Laisse partir la réponse avant d'arrêter.
        if self.on_quit is not None:
            asyncio.get_running_loop().call_later(0.05, self.on_quit)

    def _get_environment(self) -> tuple[Any, ...]:
        return (vardict(self.env.to_dict()),)

    def _list_modules(self) -> tuple[Any, ...]:
        return ([vardict(state.to_dict()) for state in self.manager.states()],)

    def _get_module(self, module_id: str) -> tuple[Any, ...]:
        return (vardict(self.manager.state(module_id).to_dict()),)

    async def _set_module_enabled(self, module_id: str, enabled: bool) -> tuple[Any, ...]:
        state = await self.manager.set_enabled(module_id, enabled)
        return (vardict(state.to_dict()),)

    def _get_settings_schema(self, module_id: str) -> tuple[Any, ...]:
        schema = []
        for setting in self.manager.registry.info(module_id).settings:
            entry = vardict(setting.describe())
            entry["default"] = setting_variant(setting, setting.default_value())
            entry["signature"] = GLib.Variant("s", setting.dbus_signature)
            schema.append(entry)
        return (schema,)

    def _get_settings(self, module_id: str) -> tuple[Any, ...]:
        info = self.manager.registry.info(module_id)
        values = self.manager.settings(module_id)
        return ({s.key: setting_variant(s, values[s.key]) for s in info.settings},)

    def _set_setting(self, module_id: str, key: str, value: Any) -> None:
        self.manager.set_setting(module_id, key, value)

    def _reset_setting(self, module_id: str, key: str) -> None:
        self.manager.reset_setting(module_id, key)

    async def _apply_preset(self, preset_id: str, apply: bool) -> tuple[Any, ...]:
        return (vardict(await profiles.apply_preset(self.manager, preset_id, apply=apply)),)

    async def _import_settings(self, text: str, apply: bool) -> tuple[Any, ...]:
        return (vardict(await profiles.import_settings(self.manager, text, apply=apply)),)

    async def _call_action(
        self, module_id: str, action: str, params: dict[str, Any]
    ) -> tuple[Any, ...]:
        result = await self.manager.call_action(module_id, action, params)
        return (vardict(result),)

    # -- signaux ---------------------------------------------------------------------

    def _emit_state_changed(self, state: ModuleState) -> None:
        self._emit("ModuleStateChanged", "(sa{sv})", (state.info.id, vardict(state.to_dict())))

    def _emit_setting_changed(self, module_id: str, setting: Setting, value: Any) -> None:
        self._emit(
            "SettingChanged", "(ssv)", (module_id, setting.key, setting_variant(setting, value))
        )

    def _emit_module_event(self, module_id: str, event: str, data: dict[str, Any]) -> None:
        self._emit("ModuleEvent", "(ssa{sv})", (module_id, event, vardict(data)))

    def _emit_language_changed(self, code: str) -> None:
        self._emit("LanguageChanged", "(s)", (code,))

    def _emit(self, name: str, signature: str, args: tuple[Any, ...]) -> None:
        if self._connection is None:
            return
        self._connection.emit_signal(
            None, OBJECT_PATH, INTERFACE, name, GLib.Variant(signature, args)
        )

    # -- plomberie Gio -----------------------------------------------------------------

    def _on_get_property(
        self, _conn: Any, _sender: str, _path: str, _iface: str, name: str
    ) -> GLib.Variant | None:
        if name == "Version":
            return GLib.Variant("s", __version__)
        return None

    def _on_method_call(
        self,
        _conn: Gio.DBusConnection,
        _sender: str,
        _path: str,
        _iface: str,
        method: str,
        parameters: GLib.Variant,
        invocation: Gio.DBusMethodInvocation,
    ) -> None:
        handler = self._methods.get(method)
        if handler is None:
            invocation.return_dbus_error(
                "org.freedesktop.DBus.Error.UnknownMethod", f"Unknown method: {method}"
            )
            return
        out_signature = self._out_signature(method)
        try:
            result = handler(*parameters.unpack())
        except Exception as exc:
            self._reply_error(invocation, method, exc)
            return
        if inspect.isawaitable(result):
            task = asyncio.ensure_future(self._finish(result, invocation, method, out_signature))
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)
        else:
            self._reply(invocation, out_signature, result)

    async def _finish(
        self,
        pending: Any,
        invocation: Gio.DBusMethodInvocation,
        method: str,
        out_signature: str,
    ) -> None:
        try:
            result = await pending
        except asyncio.CancelledError:
            invocation.return_dbus_error("org.saturn.Error.Cancelled", i18n.tr("Saturn is shutting down"))
            raise
        except Exception as exc:
            self._reply_error(invocation, method, exc)
            return
        self._reply(invocation, out_signature, result)

    def _out_signature(self, method: str) -> str:
        info = self._interface.lookup_method(method)
        return "(" + "".join(arg.signature for arg in info.out_args) + ")"

    @staticmethod
    def _reply(invocation: Gio.DBusMethodInvocation, signature: str, result: Any) -> None:
        if signature == "()":
            invocation.return_value(None)
        else:
            invocation.return_value(GLib.Variant(signature, result))

    @staticmethod
    def _reply_error(invocation: Gio.DBusMethodInvocation, method: str, exc: Exception) -> None:
        if isinstance(exc, SaturnError):
            invocation.return_dbus_error(exc.dbus_name, str(exc))
        elif isinstance(exc, TypeError):
            log.exception("Invalid arguments for %s", method)
            invocation.return_dbus_error("org.freedesktop.DBus.Error.InvalidArgs", str(exc))
        else:
            log.exception("Erreur interne pendant %s", method)
            invocation.return_dbus_error("org.saturn.Error.Failed", i18n.tr("Internal Saturn error"))
