p = '/home/feng/skyward-build/crates/skyward-ui/src/app/power.rs'
s = open(p, encoding='utf-8').read()

old = "            self.charging = Some(Charging { since: now, shown, dark_after: dark });"
new = ("            // The charging screen goes once it has shown, and the page it\n"
       "            // covered stays: on this phone a cable is in the whole time the\n"
       "            // recovery runs, and the panel must not go dark with it.\n"
       "            self.charging = Some(Charging { since: now, shown, dark_after: false });")
assert old in s, 'charging assignment not found'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched: the charging screen no longer turns the panel off')
