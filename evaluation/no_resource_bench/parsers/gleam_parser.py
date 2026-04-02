from __future__ import annotations
from parsers.parser import CustomParser

class GleamParser(CustomParser):
    def __init__(self):
        super().__init__('gleam')
        self._extension = "gleam"

        self._doc_func_query_str = """
            (_
                (statement_comment)* @docstring .
                (function) @function
            )
        """

        self._name_body_str = """
            (function
                name: (identifier) @function.name
                body: _ @function.body
            )
        """  
        
    def _extract_doc_code(self, meta_nodes: list[tuple]) -> list[dict]:
        """
        Extract the docstrings and function code from the given meta nodes.
        """
        cnt, funcs = 0, list()
        while cnt < len(meta_nodes):
            type = meta_nodes[cnt][1]
            doc_nodes, func_node = list(), None
            if type == 'docstring':
                while cnt < len(meta_nodes) and meta_nodes[cnt][1] == 'docstring':
                    doc_nodes.append(meta_nodes[cnt][0])
                    cnt += 1
                func_node = meta_nodes[cnt][0]
                cnt += 1
            else:
                func_node = meta_nodes[cnt][0]
                cnt += 1
            
            doc, code = None, None
            start_node_line, end_node_line = None, None
            if doc_nodes:
                start_line, end_line = doc_nodes[0].start_point[0], doc_nodes[-1].end_point[0] + 1
                start_node_line = doc_nodes[0].start_point[0]
                doc = "\n".join(self._lines[start_line:end_line]).strip()
                doc = "\n".join([line.strip() for line in doc.splitlines()]).strip()
            if func_node:
                start_line, end_line = func_node.start_point[0], func_node.end_point[0] + 1
                if not start_node_line: 
                    start_node_line = func_node.start_point[0]
                end_node_line = func_node.end_point[0]
                code = "\n".join(self._lines[start_line:end_line]).strip()

            data = {'code': code, 'docstring': doc, 'start_line': start_node_line, 'end_line': end_node_line}
            funcs.append(data)

        return funcs