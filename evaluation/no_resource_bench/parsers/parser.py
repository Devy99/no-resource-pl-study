from __future__ import annotations
from abc import ABC, abstractmethod
from tree_sitter import Language, Parser

import os, warnings
warnings.filterwarnings("ignore", category=FutureWarning)

class CustomParser(ABC):
    def __init__(self, language: str):
        self._language = language
        self._grammar_path = os.path.join(os.path.dirname(__file__), "grammars", f"{language}.so")
        self._code = ""
        self._extension = ""
        self._doc_func_query_str = ""
        self._name_body_str = ""

    def parse(self, type: str = "file"):
        """
        Parse the given code according to the specified type.
        Args:
            type (str): The type of parsing to perform. Options are "file" or "function".
        Returns:
            list[dict]: A list of dictionaries containing the parsed information.
        """
        try:
            tree = self._parser.parse(self._code)
        except:
            return list()
        
        root = tree.root_node
        query = self._doc_func_query_str if type == "file" else self._name_body_str
        doc_func_query = self._parser_lang.query(query)
        captures = doc_func_query.captures(root)

        return self._extract_doc_code(captures) if type == "file" else self._extract_name_body(captures)

    @property
    def extension(self) -> str:
        return self._extension
    
    @property
    def code(self) -> str:
        return self._code
    
    @code.setter
    def code(self, code: str):
        self._code = code.encode('utf-8')
        self._lines = code.splitlines()
        self._parser_lang = Language(self._grammar_path, self._language)
        self._parser = Parser()
        self._parser.set_language(self._parser_lang)
        self._parser.set_timeout_micros(5000000)

    @abstractmethod
    def _extract_doc_code(self, meta_nodes: list[tuple]) -> list[dict]:
        """
        Extract the docstrings and function code from the given meta nodes.
        Args:
            meta_nodes (list[tuple]): A list of tuples containing the captures.
        """
        pass

    def _extract_name_body(self, meta_nodes: list[tuple]) -> dict:
        """
        Extract the function name and body from the given meta nodes.
        Args:
            meta_nodes (list[tuple]): A list of tuples containing the captures.
        """
        name, body = None, None
        for capture in meta_nodes:
            type = capture[1]
            func_name_node = capture[0]
            start_line, end_line = func_name_node.start_point[0], func_name_node.end_point[0]
            start_col, end_col = func_name_node.start_point[1], func_name_node.end_point[1]
            
            if start_line == end_line:
                code_lines = [self._lines[start_line][start_col:end_col]]
            else:
                first_line = self._lines[start_line][start_col:]
                mid_line = self._lines[start_line + 1:end_line] 
                last_line = [self._lines[end_line][:end_col]]
                code_lines = [first_line] + mid_line + last_line

            complete_code = "\n".join(code_lines)
            if type == "function.name":
                name = complete_code
            elif type == "function.body":
                body = complete_code
        
        return dict(name=name, body=body)
    
    def captures(self, type: str = "file"):
        """
        Get the captures from the parser based on the type.
        """
        try:
            tree = self._parser.parse(self._code)
        except:
            return list()
        
        root = tree.root_node
        query = self._doc_func_query_str if type == "file" else self._name_body_str
        doc_func_query = self._parser_lang.query(query)
        return doc_func_query.captures(root)