from typing import NamedTuple
from abc import ABC, abstractmethod
import tempfile, subprocess

"""
Implementation adapted from Reflexion repository: https://github.com/noahshinn/reflexion
"""

class EvaluateResult(NamedTuple):
    is_passing: bool
    status: str
    feedback: str
    extra: dict

class Evaluator(ABC):
    @abstractmethod
    def eval_script(self, command: str, path: str, timeout: int = 60):
        ...

    def create_copy_script(self, script: str) -> str:
        """
        Create a copy of the script in the container. Returns the path to the copied script.
        """
        filename = ""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write(script)
            f.flush()

            result = subprocess.run(f'docker cp {f.name} {self.container_id}:{f.name}{self.extension}', shell=True)
            if result.returncode != 0:
                raise Exception("Error copying the file to the container")
            filename = f"{f.name}{self.extension}"

        return filename

    def evaluate(self, func: str, test: str, timeout: int = 60) -> bool:
        """
        Evaluates the implementation on the benchmark tests.
        """
        code = f"""{func}

{test}
    """
        filename = self.create_copy_script(code)
        output = self.eval_script(filename, timeout)
        formatted_output = self._format_output(output)
        if output["status"] == "OK":
            return True, formatted_output
        else:
            return False, formatted_output
        
    def _format_output(self, output):
        """
        Formats the output of the test.
        """
        # Format the output of the test
        output_stderr = output['stderr']
        if output_stderr.strip():
            output_stderr = ';; ' + '\n;; '.join(output_stderr.split('\n'))
        output_stdout = output['stdout'].decode('utf-8') if output['stdout'] and type(output['stdout']) == bytes else output['stdout']
        if output_stdout.strip():
            output_stdout = ';; ' + '\n;; '.join(output_stdout.split('\n'))
        output_formatting = f""";; Test output:
;; Status: {output["status"]}
;; Stdout: {output_stdout}
;; Stderr:\n{output_stderr}
"""
        return output_formatting