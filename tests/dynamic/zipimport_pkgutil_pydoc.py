# Differential regression test for CPython frozen importlib aliases (_frozen_importlib,
# _frozen_importlib_external), Lib/zipimport.py, Lib/pkgutil.py, and Lib/pydoc.py.
import importlib
import _frozen_importlib
import _frozen_importlib_external
import zipimport
import pkgutil
import pydoc

print("frozen_is_bootstrap:", _frozen_importlib is importlib._bootstrap)
print("frozen_ext_is_bootstrap_ext:", _frozen_importlib_external is importlib._bootstrap_external)
print("zip_bootstrap:", zipimport._bootstrap is importlib._bootstrap)
print("zip_bootstrap_ext:", zipimport._bootstrap_external is importlib._bootstrap_external)
print("zipimporter:", zipimport.zipimporter.__name__, issubclass(zipimport.ZipImportError, ImportError))
print("pkgutil_iter:", callable(pkgutil.iter_modules), callable(pkgutil.iter_importers))
print("pydoc_pager:", callable(pydoc.pager), pydoc.plain("hello"))
