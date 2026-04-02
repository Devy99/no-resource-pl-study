from __future__ import annotations
from abc import ABC, abstractmethod

import os, pickle, warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class Strategy(ABC):
    def __init__(self):
        self._strategy_name = self.__class__.__name__
        self._system_prompt = None
        self._cache_dir = os.path.join(os.path.dirname(__file__), f".cache/{self._strategy_name.lower()}")
        self._cached_messages = dict()

    @property
    def system_prompt(self) -> str:
        return self._system_prompt
    
    @system_prompt.setter
    def system_prompt(self, system_prompt: str):
        self._system_prompt = system_prompt

    @abstractmethod
    def get_context(self, prompt: str) -> list[dict]:
        """
        Generate the message context to be used in the LLM for the given prompt.
        Args:
            prompt (str): The prompt received from the user.
        Returns:
            list[dict]: The message context to be used in the LLM.
        """
        pass
    
    def generate_cache(self, prompts: list[str], label: str, override_cache: bool = False) -> dict:
        """
        Generate the message context for the given prompts and cache them.
        Args:
            prompts (list[str]): The prompts received from the user.
            label (str): The label specifying the type of prompts
        Returns:
            dict: structured as {prompt: [message1, message2, ...]}.
        """
        cache_filepath = os.path.join(self._cache_dir, f"{label}.pkl")
        if override_cache and os.path.exists(cache_filepath):
            print(f"Cache file {cache_filepath} removed.")
            os.remove(cache_filepath)
            assert not os.path.exists(cache_filepath), "Cache file removal failed."

        if os.path.exists(cache_filepath):
            with open(cache_filepath, "rb") as f:
                self._cached_messages = pickle.load(f)

            print(f"Cache messages loaded from {cache_filepath}.")
            return self._cached_messages
        
        print(f"Cache file {cache_filepath} does not exist in local storage.")
        print(f"Generating cache for strategy {self._strategy_name}...")
        for prompt in prompts:
            self._cached_messages[prompt] = self.get_context(prompt)
        
        os.makedirs(os.path.dirname(cache_filepath), exist_ok=True)
        with open(cache_filepath, "wb") as f:
            pickle.dump(self._cached_messages, f)

        print(f"Cache generated and saved to {cache_filepath}.")
        return self._cached_messages