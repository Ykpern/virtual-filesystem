"""Replay virtual filesystem operations, audit rejected paths and generate a recursive virtual directory manifest without touching host data."""
from filesystem_tree import VFS

def base_run(data):
    fs = VFS()
    results = []
    for op in data['operations']:
        try:
            if op['type'] == 'mkdir':
                fs.mkdir(op['path'])
                value = None
            elif op['type'] == 'write':
                fs.write(op['path'], op['value'])
                value = None
            elif op['type'] == 'read':
                value = fs.read(op['path'])
            elif op['type'] == 'ls':
                value = fs.ls(op['path'])
            else:
                raise ValueError('Unknown operation')
            results.append({'operation': op['type'], 'path': op['path'], 'value': value, 'success': True})
        except (ValueError, KeyError, FileExistsError, IsADirectoryError, NotADirectoryError, IndexError) as exc:
            results.append({'operation': op['type'], 'path': op['path'], 'success': False, 'error': type(exc).__name__})

    def manifest(tree, prefix=''):
        out = []
        for name, node in sorted(tree.items()):
            path = prefix + '/' + name
            if isinstance(node, dict):
                out.extend([{'path': path, 'kind': 'directory'}] + manifest(node, path))
            else:
                out.append({'path': path, 'kind': 'file', 'size': len(node.encode('utf-8'))})
        return out
    return {'events': results, 'manifest': manifest(fs.root), 'rejected': sum((not r['success'] for r in results))}


from filesystem_index import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
