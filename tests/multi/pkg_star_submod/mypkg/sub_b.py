import socket

__all__ = ('gamma',)
if hasattr(socket, 'AF_UNIX'):
    __all__ += ('delta',)

gamma = 3
delta = 4
not_exported = 5
