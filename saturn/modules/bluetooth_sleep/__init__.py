from saturn.i18n import N_
from saturn.module import Category, ModuleInfo

MANIFEST = ModuleInfo(
    id="bluetooth_sleep",
    name=N_("Bluetooth on sleep"),
    description=N_(
        "Turns Bluetooth off just before sleep, and back on at wake-up, only if Saturn "
        "turned it off. Headphones no longer reconnect to the sleeping computer."
    ),
    category=Category.ENERGY,
    entrypoint=".module:BluetoothSleepModule",
    default_enabled=False,
    icon="bluetooth",
)
