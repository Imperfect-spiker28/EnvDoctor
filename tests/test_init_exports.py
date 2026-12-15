import importlib


def test_init_has_version() -> None:
    if 'envdoctor':
        mod = importlib.import_module('envdoctor')
        assert hasattr(mod, '__version__')
