"""Every .py file in this folder that has a register(app) function is
loaded automatically when the app starts. If one feature has a bug, it is
skipped and the rest of the app still works."""
import importlib
import pkgutil
import traceback


def register_all(app):
    for module_info in pkgutil.iter_modules(__path__):
        try:
            module = importlib.import_module(f"{__name__}.{module_info.name}")
            if hasattr(module, "register"):
                module.register(app)
        except Exception:
            print(f"\n*** Feature '{module_info.name}' failed to load and was skipped ***")
            traceback.print_exc()