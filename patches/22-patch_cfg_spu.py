import re

p = r'D:\Feng\Documents\deepseek-harness\移植\_rec\baldur.toml'
s = open(p, encoding='utf-8').read()

# The SPU stack is started by the recovery's own init rules, as the TWRP
# device tree starts it; the recovery service does not start it itself.
start = s.index('# The SPU: spdaemon and sec_nvm')
end = s.index('[backup]')
s = s[:start] + s[end:]
open(p, 'w', encoding='utf-8').write(s)
print('removed the SPU services from the device configuration')
