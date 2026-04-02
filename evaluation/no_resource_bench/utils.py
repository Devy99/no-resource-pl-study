from strategy.rag import Rag
from strategy.manual import Manual
from strategy.zeroshot import ZeroShot
from strategy.fewshot_embeddings import FewShotEmbeddings

from evaluator.gleam_evaluator import GleamEvaluator
from evaluator.moonbit_evaluator import MoonBitEvaluator

import os, numpy as np

def evaluator_factory(language: str) -> object:
    """
    Factory function to create the appropriate evaluator instance based on the provided language.
    """
    language = language.lower()
    if language == "gleam":
        return GleamEvaluator()
    elif language == "moonbit":
        return MoonBitEvaluator()
    else:
        raise ValueError(f"Unknown language: {language}")
    

def strategy_factory(strategy: str, language: str, override_cache: bool = False) -> object:
    """
    Factory function to create the appropriate strategy instance based on the provided strategy name.
    """
    kwargs = dict()
    language_lw = language.lower()
    embeddings_dir = os.path.join(os.path.dirname(__file__), '.embeddings')
    if not os.path.exists(embeddings_dir):
        os.makedirs(embeddings_dir, exist_ok=True)

    if strategy == "zeroshot":
        return ZeroShot()
    elif strategy == "fewshot":
        kwargs['model'] = "text-embedding-3-large"
        kwargs['num_shots'] = 5
        kwargs['docs_filepath'] = os.path.join(os.path.dirname(__file__), 'knowledge_bases', f'{language_lw}_few_shot_functions.jsonl')
        fewshot_embeddings_dir = os.path.join(embeddings_dir, f"fewshot_embeddings_{language_lw}")
        if override_cache and os.path.exists(fewshot_embeddings_dir): 
            os.remove(fewshot_embeddings_dir)

        kwargs['vector_store_filepath'] = fewshot_embeddings_dir
        return FewShotEmbeddings(**kwargs)
    
    elif strategy == "manual":
        kwargs['language'] = language
        kwargs['docs_filepath'] =  os.path.join(os.path.dirname(__file__), 'manuals', f'{language_lw}_manual.md')
        return Manual(**kwargs)
    
    elif strategy == "rag":
        kwargs['language'] = language
        kwargs['model_name'] = "gpt-4o-mini-2024-07-18"
        kwargs['embedding_model'] = "text-embedding-3-large"
        kwargs['num_results'] = 5
        kwargs['docs_filepath'] = os.path.join(os.path.dirname(__file__), 'docs', language_lw)
        doc_embeddings_dir = os.path.join(embeddings_dir, f"rag_embeddings_{language_lw}")
        if override_cache and os.path.exists(doc_embeddings_dir): 
            os.remove(doc_embeddings_dir)

        kwargs['vector_store_filepath'] = doc_embeddings_dir
        return Rag(**kwargs)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

def print_messages(messages: list[dict]):
    for message in messages:
        print(f"---------------------------- {message['role'].upper()} ----------------------------")
        print(message['content'])
        print("------------------------------------------------------------------------------------")


def postprocess_completion(parser, completion: str, benchmark: str) -> str:
    """
    Postprocess the completion using the provided parser.
    This function captures the method from the completion and returns the cutted code.
    """

    # Retain 2 functions for humaneval and mbpp benchmarks, 3 for others
    if benchmark == "humaneval" or benchmark == "mbpp":
        n_cuts = 4
    else:
        n_cuts = 6

    parser.code = completion
    captures = parser.captures("method")

    if len(captures) > n_cuts:
        captures = captures[0:n_cuts] 
        end_line = captures[-1][0].end_point[0]
        cutted_code = completion.split('\n',)[:end_line+1]
        cutted_code = '\n'.join(cutted_code)
    else:
        cutted_code = completion

    return cutted_code

def estimator(n: int, c: int, k: int) -> float:
    """
    :param n: total number of samples
    :param c: number of correct samples
    :param k: k in pass@$k
    """
    if n - c < k: return 1.0
    return 1.0 - np.prod(1.0 - k / np.arange(n - c + 1, n + 1))