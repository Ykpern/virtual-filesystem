from pathlib import PurePosixPath

class VFS:

    def __init__(self):
        self.root = {}

    def _parts(self, path):
        p = PurePosixPath(path)
        if not p.is_absolute() or '..' in p.parts:
            raise ValueError('Use an absolute virtual path')
        return p.parts[1:]

    def _node(self, parts):
        current = self.root
        for name in parts:
            current = current[name]
            if not isinstance(current, dict):
                raise NotADirectoryError(name)
        return current

    def mkdir(self, path):
        parts = self._parts(path)
        parent = self._node(parts[:-1])
        if parts[-1] in parent:
            raise FileExistsError(path)
        parent[parts[-1]] = {}

    def write(self, path, data):
        parts = self._parts(path)
        parent = self._node(parts[:-1])
        if isinstance(parent.get(parts[-1]), dict):
            raise IsADirectoryError(path)
        parent[parts[-1]] = data

    def read(self, path):
        parts = self._parts(path)
        data = self._node(parts[:-1])[parts[-1]]
        if isinstance(data, dict):
            raise IsADirectoryError(path)
        return data

    def ls(self, path='/'):
        return sorted(self._node(self._parts(path)))
if __name__ == '__main__':
    fs = VFS()
    fs.mkdir('/docs')
    fs.write('/docs/hello.txt', 'Hello from VFS')
    print('Root:', fs.ls())
    print('Docs:', fs.ls('/docs'))
    print(fs.read('/docs/hello.txt'))
