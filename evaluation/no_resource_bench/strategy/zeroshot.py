from __future__ import annotations
from strategy.strategy import Strategy

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class ZeroShot(Strategy):
    def __init__(self):
        super().__init__()

    def get_context(self, prompt: str) -> list[dict]:
        """
        Generate the message context to be used in the LLM for the given prompt.
        Args:
            prompt (str): The prompt received from the user.
        Returns:
            list[dict]: The message context to be used in the LLM.
        """
        return [
            {"role": "system", "content": self._system_prompt},
            {"role": "user", "content": prompt},
        ]
    