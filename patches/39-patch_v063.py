p = '/home/feng/skyward-build/crates/skyward/src/ui.rs'
s = open(p, encoding='utf-8').read()

old = '''            for s in services.iter().filter(|s| !s.oneshot && s.uses(&point)) {'''
new = '''            // Only the program's own file makes a mount used, as the
            // recovery this phone shipped with counted it: the folders of
            // libraries it searches reach into the system's mounts, and a
            // mount is not in use because a library folder of it is there.
            for s in services.iter().filter(|s| !s.oneshot && Path::new(&s.path).starts_with(&point)) {'''
assert old in s, 'uses filter not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: a mount is used only by a program that runs from it')
