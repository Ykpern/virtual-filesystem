from filesystem_tree import VFS
fs = VFS()
fs.mkdir('/a')
fs.write('/a/x', 'demo')
assert fs.read('/a/x') == 'demo'
assert fs.ls('/a') == ['x']
assert fs.ls() == ['a']
try:
    fs.write('/a', 'invalid')
except IsADirectoryError:
    pass
else:
    raise AssertionError('Directory overwritten')
print('4 checks passed')
