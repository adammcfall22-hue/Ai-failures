import ast, sys, os, collections, json
sys.dont_write_bytecode = True
ROOT = "/workspace/joint-itq-qwen"
sys.path.insert(0, ROOT)
import numpy as np

def load_kivy_core():
    path = os.path.join(ROOT, "kivy_app_fixed.py")
    tree = ast.parse(open(path).read())
    keep = []
    names = {"joint_itq","init_littlebit2","reconstruct_lb","_factor_error","forward_lb","clip_grad","WordITQ","DistinctionProcess"}
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names:
            keep.append(n)
        elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {"CONFIG","CORPUS"} for t in n.targets):
            keep.append(n)
    ns = {"np": np, "collections": collections, "json": json, "os": os,
          "load_or_fetch_dict": lambda words: {}}
    exec(compile(ast.Module(body=keep, type_ignores=[]), path, "exec"), ns)
    return ns
