from __future__ import annotations

import asyncio
import os
import shutil
import socket
import subprocess
import sys
import textwrap
import time
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any

import pytest
# Avant tout usage de GSettings : les tests ne touchent jamais aux réglages du bureau.
os.environ["GSETTINGS_BACKEND"] = "memory"

from gi.repository import Gio, GLib  # noqa: E402

from saturn import BUS_NAME, INTERFACE, OBJECT_PATH
from saturn.config import Config
from saturn.desktop import Desktop, Environment, Family, SessionType
from saturn.manager import ModuleManager
from saturn.registry import Registry


@pytest.fixture(autouse=True)
def english_by_default():
    """Each test starts in English (the default language) and leaves it in English."""
    from saturn import i18n

    i18n.set_language("en")
    yield
    i18n.set_language("en")


#: The real home folder, read before any test moves HOME.
REAL_HOME = os.path.realpath(os.path.expanduser("~"))
#: The checkout may live in the home folder: tests can write there (caches, fixtures).
REPO = os.path.realpath(Path(__file__).resolve().parents[1])
#: Writes into the real home folder seen during the current test.
home_writes: list[str] = []
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


def _in_real_home(path: Any) -> bool:
    if isinstance(path, int) or path is None:
        return False
    try:
        name = os.path.realpath(os.fsdecode(path))
    except (TypeError, ValueError):
        return False
    if name.endswith(".pyc") or name == REPO or name.startswith(REPO + os.sep):
        return False
    return name == REAL_HOME or name.startswith(REAL_HOME + os.sep)


def _guard_home(event: str, args: tuple[Any, ...]) -> None:
    """Any test that writes in the real home folder fails (audit hook, see the fixture below)."""
    if event == "open":
        path, mode, flags = args
        writing = any(c in (mode or "") for c in "wax+") if isinstance(mode, str) else bool(flags & _WRITE_FLAGS)
        targets = [path] if writing else []
    elif event in {"os.mkdir", "os.remove", "os.rmdir", "os.truncate", "os.chmod", "os.utime"}:
        targets = [args[0]]
    elif event in {"os.rename", "os.link", "os.symlink", "shutil.copyfile", "shutil.move"}:
        targets = [args[0], args[1]] if event in {"os.rename", "shutil.move"} else [args[1]]
    else:
        return
    for target in targets:
        if _in_real_home(target):
            home_writes.append(f"{event} {os.fsdecode(target)}")
            raise PermissionError(f"test wrote in the real home folder: {os.fsdecode(target)}")


sys.addaudithook(_guard_home)


@pytest.fixture(autouse=True)
def isolated_xdg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Each test writes in a temporary folder, never in the real home folder.

    HOME and the XDG folders point to ``tmp_path``. GLib reads the user folders once per
    process, so its helpers are pointed there too. Any write into the real home folder fails
    the test, even when the code under test catches the error.
    """
    home = tmp_path / "_home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    for variable, name in (
        ("XDG_CONFIG_HOME", "config"),
        ("XDG_DATA_HOME", "data"),
        ("XDG_STATE_HOME", "state"),
        ("XDG_CACHE_HOME", "cache"),
    ):
        monkeypatch.setenv(variable, str(tmp_path / name))
    monkeypatch.setattr(GLib, "get_home_dir", lambda: str(home))
    monkeypatch.setattr(GLib, "get_user_cache_dir", lambda: str(tmp_path / "cache"))
    monkeypatch.setattr(GLib, "get_user_data_dir", lambda: str(tmp_path / "data"))
    monkeypatch.setattr(GLib, "get_user_config_dir", lambda: str(tmp_path / "config"))
    monkeypatch.setattr(GLib, "get_user_special_dir", lambda _kind: str(home))
    home_writes.clear()
    yield tmp_path
    found, home_writes[:] = list(home_writes), []
    assert not found, f"the test wrote in the real home folder: {found}"


@pytest.fixture
def env() -> Environment:
    return Environment(Desktop.GNOME, Family.GNOME, SessionType.WAYLAND, "GNOME")


@pytest.fixture
def run() -> Callable[[Coroutine[Any, Any, Any]], Any]:
    return asyncio.run


FAKE_MODULES: dict[str, str] = {
    "__init__.py": "",
    "alpha/__init__.py": """
        from saturn.module import Category, ModuleInfo
        from saturn.settings import Setting, SettingType

        MANIFEST = ModuleInfo(
            id="alpha",
            name="Alpha",
            description="Module activé par défaut",
            category=Category.TOOLS,
            entrypoint=".impl:Alpha",
            default_enabled=True,
            settings=(
                Setting("level", SettingType.INT, 3, "Niveau", minimum=0, maximum=10),
                Setting("mode", SettingType.CHOICE, "fast", "Mode", choices=("fast", "slow")),
            ),
        )
    """,
    "alpha/impl.py": """
        from saturn.module import Module, action

        EVENTS = []

        class Alpha(Module):
            async def start(self):
                EVENTS.append("start")

            async def stop(self):
                EVENTS.append("stop")

            def on_setting_changed(self, key, value):
                EVENTS.append(("setting", key, value))

            @action()
            async def echo(self, params):
                self.ctx.emit("echoed", params)
                return {"echo": params.get("text", ""), "level": self.ctx.setting("level")}
    """,
    "beta/__init__.py": """
        from saturn.module import Category, ModuleInfo

        MANIFEST = ModuleInfo(
            id="beta",
            name="Beta",
            description="Module désactivé par défaut",
            category=Category.TOOLS,
            entrypoint=".impl:Beta",
        )
    """,
    "beta/impl.py": """
        from saturn.module import Module

        class Beta(Module):
            pass
    """,
    "gamma/__init__.py": """
        from saturn.module import Category, ModuleInfo, Requirement

        MANIFEST = ModuleInfo(
            id="gamma",
            name="Gamma",
            description="Dépend d'un programme absent",
            category=Category.SYSTEM,
            entrypoint=".impl:Gamma",
            default_enabled=True,
            requirements=(Requirement.binary("saturn-binaire-inexistant", "paquet-fictif"),),
        )
    """,
    "gamma/impl.py": """
        from saturn.module import Module

        class Gamma(Module):
            pass
    """,
    "broken/__init__.py": """
        from saturn.module import Category, ModuleInfo

        MANIFEST = ModuleInfo(
            id="broken",
            name="Broken",
            description="Plante au démarrage",
            category=Category.TOOLS,
            entrypoint=".impl:Broken",
        )
    """,
    "broken/impl.py": """
        from saturn.module import Module

        class Broken(Module):
            async def start(self):
                raise RuntimeError("boum")
    """,
    "nomanifest/__init__.py": "VALUE = 1\n",
}


@pytest.fixture
def fake_package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Crée un paquet de modules factices importable sous un nom unique."""
    name = f"fake_modules_{abs(hash(tmp_path)) % 10**8}"
    root = tmp_path / "pkgs" / name
    for relative, source in FAKE_MODULES.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(source))
    monkeypatch.syspath_prepend(str(tmp_path / "pkgs"))
    yield name
    for module_name in [m for m in sys.modules if m == name or m.startswith(name + ".")]:
        del sys.modules[module_name]


@pytest.fixture
def manager(fake_package: str, env: Environment, isolated_xdg: Path) -> ModuleManager:
    mgr = ModuleManager(Registry(fake_package), Config.load(), env)
    mgr.discover()
    return mgr


# -- bus D-Bus privé et vrai démon -------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent


def _unix_sockets_allowed() -> bool:
    try:
        socket.socket(socket.AF_UNIX).close()
    except OSError:
        return False
    return True


needs_dbus = pytest.mark.skipif(
    shutil.which("dbus-daemon") is None or not _unix_sockets_allowed(),
    reason="dbus-daemon absent ou sockets Unix interdits (bac à sable)",
)


@pytest.fixture
def bus(isolated_xdg: Path):
    """Bus de session jetable : ``(adresse, connexion)``."""
    test_bus = Gio.TestDBus.new(Gio.TestDBusFlags.NONE)
    test_bus.up()
    address = test_bus.get_bus_address()
    connection = Gio.DBusConnection.new_for_address_sync(
        address,
        Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
        | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
        None,
        None,
    )
    yield address, connection
    connection.close_sync(None)
    test_bus.down()


def spawn_daemon(address: str, *args: str) -> subprocess.Popen[str]:
    # Bureau fixe pour des tests reproductibles : GNOME sous Wayland.
    env = dict(
        os.environ,
        DBUS_SESSION_BUS_ADDRESS=address,
        PYTHONPATH=str(ROOT),
        XDG_CURRENT_DESKTOP="GNOME",
        XDG_SESSION_TYPE="wayland",
    )
    # Bus système = bus de test, sauf si le test en fournit un : rien ne touche au vrai système.
    env.setdefault("DBUS_SYSTEM_BUS_ADDRESS", address)
    env["GSETTINGS_BACKEND"] = "memory"
    return subprocess.Popen(
        [sys.executable, "-m", "saturn", "--verbose", *args],
        env=env,
        stderr=subprocess.PIPE,
        text=True,
    )


def wait_for_owner(connection: Gio.DBusConnection, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        reply = connection.call_sync(
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "NameHasOwner", GLib.Variant("(s)", (BUS_NAME,)), None,
            Gio.DBusCallFlags.NONE, -1, None,
        )
        if reply.unpack()[0]:
            _wait_for_modules(connection, deadline)
            return
        time.sleep(0.05)
    raise TimeoutError(f"{BUS_NAME} n'est jamais apparu sur le bus")


def _wait_for_modules(connection: Gio.DBusConnection, deadline: float) -> None:
    """Le nom est pris avant que les modules soient tous démarrés. L'attente fait tourner la
    boucle : un test peut servir lui-même ce qu'un module appelle en démarrant."""
    while time.monotonic() < deadline:
        replies: list[Any] = []

        def done(link: Gio.DBusConnection, result: Gio.AsyncResult, replies: list[Any] = replies) -> None:
            try:
                replies.append(link.call_finish(result).unpack()[0])
            except GLib.Error:  # démon arrêté entre-temps : au test de le dire
                replies.append([])

        connection.call(BUS_NAME, "/org/saturn/Daemon", "org.saturn.Daemon1", "ListModules", None, None,
                        Gio.DBusCallFlags.NO_AUTO_START, 5000, None, done)
        while not replies and time.monotonic() < deadline:
            GLib.MainContext.default().iteration(False)
            time.sleep(0.005)
        modules = replies[0] if replies else []
        if all(m["running"] or m.get("error") for m in modules if m["enabled"] and m.get("available", True)):
            return
        time.sleep(0.02)


def call_daemon(connection, method, args=None, signature=None):
    params = GLib.Variant(signature, args) if signature else None
    reply = connection.call_sync(
        BUS_NAME, OBJECT_PATH, INTERFACE, method, params, None, Gio.DBusCallFlags.NONE, 5000, None
    )
    return reply.unpack()


def stop_process(process: subprocess.Popen[str]) -> int:
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
    return process.returncode


@pytest.fixture
def daemon(bus):
    """Vrai ``saturnd`` sur le bus privé ; renvoie la connexion du test."""
    address, connection = bus
    process = spawn_daemon(address)
    try:
        wait_for_owner(connection)
        yield connection
    finally:
        assert stop_process(process) == 0, process.stderr.read()
