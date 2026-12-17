import sys

print(sys.platform, sys.maxsize, sys.maxunicode, sys.byteorder, sys.hexversion)
print(sys.builtin_module_names)
print('posix' in sys.builtin_module_names, 'nt' in sys.builtin_module_names)
print(sys.getfilesystemencoding(), sys.getfilesystemencodeerrors())
print(sys.audit('x', 1, 2), sys._get_cpu_count_config())
print(sys.implementation.name, sys.implementation.cache_tag, sys.implementation.hexversion, sys.implementation._multiarch)
print(type(sys.implementation).__name__, type(sys).__name__)
print(len(sys.argv), sys.platform == 'darwin')


def frame_kind():
    return type(sys._getframe().f_locals).__name__


print(frame_kind())
sys.modules['canopy_test'] = 5
print(sys.modules['canopy_test'], 'canopy_test' in sys.modules, type(sys.modules).__name__)
m = sys
print(m.platform)


def where():
    return sys.platform


print(where())
