from __future__ import annotations
from strategy.strategy import Strategy

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class Manual(Strategy):
    def __init__(self,  docs_filepath: str = None, language: str = ""):
        super().__init__()
        self.__language = language
        self.__doc = open(docs_filepath, "r").read() 

    def get_context(self, prompt: str) -> list[dict]:
        """
        Generate the message context to be used in the LLM for the given prompt.
        Args:
            prompt (str): The prompt received from the user.
        Returns:
            list[dict]: The message context to be used in the LLM.
        """

        system_prompt = """You are an AI that only responds with {language} code, NOT ENGLISH. You will be given a function signature and its docstring by the user (under the [[Prompt]] section) and the {language} documentation (under the [[Documentation]] section) to help you implement the function. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```""".format(language=self.__language)

        if prompt in self._cached_messages:
            return self._cached_messages[prompt]

        doc_augmented_prompt = f"[[Prompt]]\n{prompt}\n\n[[Documentation]]\n{self.__doc}"
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": doc_augmented_prompt},
        ]
    