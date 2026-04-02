from __future__ import annotations
from parsers.parser import CustomParser

class MoonBitParser(CustomParser):
    def __init__(self):
        super().__init__('moonbit')
        self._extension = "mbt"

        self._doc_func_query_str = """
            (structure
                (comment)* @docstring
                (structure_item
                    (function_definition) @function
                )
            )
            (
            (comment)* @docstring
            (semicolon (automatic_semicolon))
                (structure_item
                    (function_definition) @function
                )
            )
            """
        
        self._name_body_str = """
            (
            function_definition
                (function_identifier (lowercase_identifier) @function.name)
                (block_expression) @function.body
            )
        """
        
    def _extract_doc_code(self, meta_nodes: list[tuple]) -> list[dict]:
        """
        Extract the docstrings and function code from the given meta nodes.
        """
        meta_nodes = list(dict.fromkeys(meta_nodes))
        
        cnt = 0
        funcs = list()
        while cnt < len(meta_nodes):
            type = meta_nodes[cnt][1]
            doc_nodes = list()
            func_node = None
            if type == 'docstring':
                skip_node = False
                previous_start_line = None
                while cnt < len(meta_nodes) and meta_nodes[cnt][1] == 'docstring':
                    current_start_line = meta_nodes[cnt][0].start_point[0]
                    if previous_start_line is not None and current_start_line != previous_start_line + 1:
                        skip_node = True
                        break

                    previous_start_line = current_start_line
                    doc_nodes.append(meta_nodes[cnt][0])
                    cnt += 1
                
                if skip_node: continue
                last_doc_line = doc_nodes[-1].end_point[0]
                if cnt < len(meta_nodes) and meta_nodes[cnt][1] == 'function' and meta_nodes[cnt][0].start_point[0] == last_doc_line + 1:
                    func_node = meta_nodes[cnt][0]
                    cnt += 1
            elif type == 'function':
                func_node = meta_nodes[cnt][0]
                cnt += 1

            if not func_node:
                continue
            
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