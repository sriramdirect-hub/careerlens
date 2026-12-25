"""Every .py file in this folder that has a register(app) function is
loaded automatically when the app starts. If a feature cannot load, the app
stops, so that it never runs without its security checks."""
import importlib
import pkgutil


def register_all(app):
    for module_info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{module_info.name}")
        if hasattr(module, "register"):
            module.register(app)
