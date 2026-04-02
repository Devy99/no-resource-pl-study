from __future__ import annotations
from strategy.strategy import Strategy
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

import os, warnings, pandas as pd
warnings.filterwarnings("ignore", category=FutureWarning)

class FewShotEmbeddings(Strategy):
    def __init__(self, num_shots: int = 5, model = "text-embedding-3-large",
                 docs_filepath: str = None, vector_store_filepath: str = None):
        super().__init__()
        self.__num_shots = num_shots
        self.__model = model
        self.__docs_filepath = docs_filepath
        self.__vector_store_filepath = vector_store_filepath
        self.__init_retriever()

    def get_context(self, prompt: str) -> list[dict]:
        """
        Generate the message context to be used in the LLM for the given prompt.
        Args:
            prompt (str): The prompt received from the user.
        Returns:
            list[dict]: The message context to be used in the LLM.
        """
        if prompt in self._cached_messages:
            return self._cached_messages[prompt]
    
        messages = [
            {"role": "system", "content": self._system_prompt}
        ]

        shots = self.__retriever.similarity_search(prompt, k=self.__num_shots)
        for p in shots:
            messages += [
                {"role": "user", "content": p.metadata["prompt"]},
                {"role": "assistant", "content": self.__wrap_answer(p.metadata["implementation"])},
            ]

        messages += [
            {"role": "user", "content": prompt}
        ]
        
        return messages
    
    def __init_retriever(self):
        """
        Initialize the retriever with the documents.
        """
        embeddings = OpenAIEmbeddings(model=self.__model)
        if os.path.exists(self.__vector_store_filepath):
            vector_store = FAISS.load_local(
                self.__vector_store_filepath, embeddings, allow_dangerous_deserialization=True
            )
            print("Loaded existing vector store.")
        else:
            print("Creating new vector store.")
            df = pd.read_json(self.__docs_filepath, orient="records", lines=True)

            documents = list()
            for _, row in df.iterrows():
                documents.append(
                    Document(
                        page_content=row["prompt"],
                        metadata=row.to_dict(),
                    )
                )

            vector_store = FAISS.from_documents(documents, embeddings)
            vector_store.save_local(self.__vector_store_filepath)

        self.__retriever = vector_store

    def __wrap_answer(self, answer: str):
        return f"```\n{answer}\n```"