# Differential regression test for CPython frozen importlib aliases (_frozen_importlib,
# _frozen_importlib_external), Lib/zipimport.py, Lib/pkgutil.py, and Lib/pydoc.py.
import importlib
import _frozen_importlib
import _frozen_importlib_external
import zipimport
import pkgutil

print("frozen_eq_bootstrap:", _frozen_importlib == importlib._bootstrap, _frozen_importlib.__name__)
print("frozen_ext_eq_bootstrap_ext:", _frozen_importlib_external == importlib._bootstrap_external, _frozen_importlib_external.__name__)
print("zipimporter:", zipimport.zipimporter.__name__, issubclass(zipimport.ZipImportError, ImportError))
print("zip_path_sep:", zipimport.path_sep, isinstance(zipimport._zip_directory_cache, dict))
print("pkgutil_iter:", callable(pkgutil.iter_modules), callable(pkgutil.iter_importers))

def check_pydoc_compiles(run: bool) -> str:
    if run:
        import pydoc
        return pydoc.plain("hello")
    return "compiled"

print("pydoc:", check_pydoc_compiles(False))
