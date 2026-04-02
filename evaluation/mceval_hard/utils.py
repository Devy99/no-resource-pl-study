from evaluator.python_evaluator import PythonEvaluator
from evaluator.java_evaluator import JavaEvaluator
from evaluator.julia_evaluator import JuliaEvaluator
from evaluator.lua_evaluator import LuaEvaluator
from evaluator.r_evaluator import REvaluator
from evaluator.rkt_evaluator import RacketEvaluator
from evaluator.haskell_evaluator import HaskellEvaluator
from evaluator.gleam_evaluator import GleamEvaluator
from evaluator.moonbit_evaluator import MoonBitEvaluator

import numpy as np

def evaluator_factory(language: str) -> object:
    """
    Factory function to create the appropriate evaluator instance based on the provided language.
    """
    language = language.lower()
    if language == "python":
        return PythonEvaluator()
    elif language == "java":
        return JavaEvaluator()
    elif language == "julia":
        return JuliaEvaluator()
    elif language == "lua":
        return LuaEvaluator()
    elif language == "r":
        return REvaluator()
    elif language == "racket":
        return RacketEvaluator()
    elif language == "haskell":
        return HaskellEvaluator()
    elif language == "gleam":
        return GleamEvaluator()
    elif language == "moonbit":
        return MoonBitEvaluator()
    else:
        raise ValueError(f"Unknown language: {language}")
    

def print_messages(messages: list[dict]):
    for message in messages:
        print(f"---------------------------- {message['role'].upper()} ----------------------------")
        print(message['content'])
        print("------------------------------------------------------------------------------------")


def estimator(n: int, c: int, k: int) -> float:
    """
    :param n: total number of samples
    :param c: number of correct samples
    :param k: k in pass@$k
    """
    if n - c < k: return 1.0
    return 1.0 - np.prod(1.0 - k / np.arange(n - c + 1, n + 1))