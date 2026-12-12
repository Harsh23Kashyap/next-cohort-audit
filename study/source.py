"""Execute pinned, unmodified class ASTs without optional toolkit dependencies."""
import ast
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, Union
import numpy as np
import pandas as pd

def load_source():
    env = dict(ABC=ABC, abstractmethod=abstractmethod, Optional=Optional, Union=Union,
               np=np, pd=pd, create_logger=logging.getLogger)
    root = Path(__file__).resolve().parents[1] / 'inputs/upstream'
    for name in ['postprocessing', 'threshold', 'balanced_group_threshold']:
        tree = ast.parse((root / f'{name}.py').read_text())
        tree.body = [n for n in tree.body if isinstance(n, (ast.ClassDef, ast.Assign))]
        exec(compile(tree, str(root / f'{name}.py'), 'exec'), env)
    return env['BalancedGroupThreshold']
