# item 7 (run-time changes of classes and names): names from dict
class Settings:
    pass


s = Settings()
defaults = {'width': 80, 'height': 24, 'title': 'term'}
for key in defaults:
    setattr(s, key, defaults[key])
for key in ['width', 'height', 'title', 'depth']:
    print(key, hasattr(s, key), getattr(s, key, -1))
delattr(s, 'width')
print(hasattr(s, 'width'), getattr(s, 'height'))
