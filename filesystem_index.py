"""Canonical hierarchy inventory with subtree sizes and invalid path isolation."""

from pathlib import PurePosixPath

def normalize(path):
    parts=PurePosixPath(path).parts
    if not path.startswith("/") or ".." in parts: raise ValueError("Invalid path")
    return "/"+"/".join(p for p in parts if p not in {"/","."})
def analyze(data):
    files={}; directories={"/"}; rejected=0
    for op in data["operations"]:
        try:
            name=normalize(op["path"])
            parent=str(PurePosixPath(name).parent)
            if op["type"]=="mkdir":
                if parent not in directories: raise ValueError("Missing parent")
                directories.add(name)
            elif op["type"]=="write":
                if parent not in directories: raise ValueError("Missing parent")
                files[name]=op["value"]
        except ValueError: rejected+=1
    usage={}
    for directory in sorted(directories):
        prefix=directory.rstrip("/")+"/"
        usage[directory]=sum(len(value.encode()) for path,value in files.items() if path.startswith(prefix))
    return {"files":sorted(files),"directory_bytes":usage,"rejected":rejected}
