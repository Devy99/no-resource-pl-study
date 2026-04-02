from __future__ import annotations
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core import StorageContext, load_index_from_storage
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.core import PromptTemplate
from llama_index.llms.openai import OpenAI
from strategy.strategy import Strategy

import os, dspy, warnings
warnings.filterwarnings("ignore", category=FutureWarning)

EXTRACT_SYSTEM_PROMPT = """\
You are an AI assistant capable to extract and summarize software documentation. \
You are given in input a file containing the documentation of a programming language and a query. \
You have to extract and summarize the pieces of the documentation relevant to the provided query. \
Also return code snippets extracted from the documentation, if available, to support the summary. \
The code snippets should be returned as they are in the documentation file. \
The documentation is provided below.
---------------------
{context_str}
---------------------
Given the documentation and not prior knowledge, answer the query.

Query: {query_str}
Answer: \
"""

class Rag(Strategy):
    def __init__(self, model_name: str = "gpt-4o-mini-2024-07-18", embedding_model: str = "text-embedding-3-large",
                 num_results: int = 5, docs_filepath: str = None, vector_store_filepath: str = None,
                 temperature=0, max_tokens: int = 1024, language: str = "") -> None:
        super().__init__()
        self.__language = language
        self.__model_name = model_name
        self.__num_results = num_results
        self.__docs_filepath = docs_filepath
        self.__vector_store_filepath = vector_store_filepath

        self.__documents = SimpleDirectoryReader(self.__docs_filepath).load_data()
        Settings.llm = OpenAI(model=model_name, temperature=temperature, max_tokens=max_tokens, seed=42)
        Settings.embed_model = OpenAIEmbedding(model=embedding_model)

        self.__init_index()
        self.__init_planner()

    def get_context(self, prompt: str) -> list[dict]:
        """
        Generate the message context to be used in the LLM for the given prompt.
        Args:
            prompt (str): The prompt received from the user.
        Returns:
            list[dict]: The message context to be used in the LLM.
        """

        system_prompt = """You are an AI that only responds with {language} code, NOT ENGLISH. You will be given a function signature and its docstring by the user (under the [[Prompt]] section) and a list of relevant documentation (under the [[Documentation]] section) to help you implement the function. Write your full implementation. You always return the signature and anything that came before it in the input prompt (such as the docstring, libraries, imports, and so on) along with the full implementation of the function. Write the output in a markdown code block. For example:\n```\n<your code here>\n```""".format(language=self.__language)

        if prompt in self._cached_messages:
            return self._cached_messages[prompt]

        response = self.__get_relevant_docs(prompt)
        doc_augmented_prompt = f"[[Prompt]]\n{prompt}\n\n[[Documentation]]\n{response}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": doc_augmented_prompt}
        ]
        
        return messages

    def __get_relevant_docs(self, prompt: str) -> str:
        result = self.__planner(task=prompt)
        _, language_queries = result.plans, result.language_queries[:5]

        retrieved_documents = list()
        for q in language_queries:
            response = self.__query_engine.query(q)
            retrieved_documents.append("---------- " + q + " ----------\n" + str(response))

        return "\n\n".join(retrieved_documents)
    
    def __init_index(self):
        if not os.path.exists(self.__vector_store_filepath):
            print(f"Creating new index at {self.__vector_store_filepath}")
            os.makedirs(self.__vector_store_filepath)
            self.__index = VectorStoreIndex.from_documents(self.__documents)
            self.__index.storage_context.persist(persist_dir=self.__vector_store_filepath)
        else:
            print(f"Loading index from local storage at {self.__vector_store_filepath}")
            storage_context = StorageContext.from_defaults(persist_dir=self.__vector_store_filepath)
            self.__index = load_index_from_storage(storage_context)

        self.__query_engine = self.__index.as_query_engine(similarity_top_k=self.__num_results)
        prompt_template = PromptTemplate(EXTRACT_SYSTEM_PROMPT)
        self.__query_engine.update_prompts({"response_synthesizer:text_qa_template": prompt_template})

    def __planner_class(self) -> dspy.Signature:
        class Plan(dspy.Signature):
            __doc__ = f"""You are an expert programming assistant. Given the signature and docstring of a function, create a step by step plan to implement the function and return a list of queries to be searched in the programming language documentation for implementing the plan. Return a plan that is language-agnostic and detailed enough to be implemented by a developer who is familiar with the task but not the specific implementation details. Return language-specific queries that a developer would search in the programming language documentation to implement the task. The queries must cover all the steps in the plan and ask for all the required syntax, logic, and mathematical operations, data structures, or specific library usage specified at each step (assume no knowledge of the target programming language).
            If a step requires multiple queries, create separate queries for each.
            For example:
            - Step: "Sort the list in ascending order."
            - Queries: ["How to sort a list"]
            - Step: "If the list is empty, return 0. Otherwise, return the sum of the list."
            - Queries: ["How to write conditional statements", "How to calculate the sum of a list"]
            DON'T specify the programming language in the queries.
            """
            task: str = dspy.InputField(desc="The signature and docstring of the function for which the plan is to be generated.")
            plans: list[str] = dspy.OutputField(desc="List of steps required to implement the task.")
            language_queries: list[str] = dspy.OutputField(desc="List of queries to be searched in the programming language documentation (max 5).")
        return Plan
    
    def __init_planner(self):
        self.__planner_lm = dspy.LM(f"openai/{self.__model_name}", 
                                 temperature=0, max_tokens=2048, 
                                 seed=42, cache=False, cache_in_memory=False)
        
        dspy.configure(lm=self.__planner_lm)
        self.__planner = dspy.Predict(self.__planner_class())
