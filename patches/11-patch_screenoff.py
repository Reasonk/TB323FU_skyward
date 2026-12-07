import re

# keep the screen on by default: this phone's panel is blanked by something
# else, and the recovery is meant to stay usable
p = '/home/feng/skyward-build/crates/skyward-ui/src/app/state.rs'
s = open(p, encoding='utf-8').read()
assert 'screen_off: 3,' in s, 'screen_off default not found'
s = s.replace('screen_off: 3,', 'screen_off: 6,', 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the screen is never turned off by itself')
