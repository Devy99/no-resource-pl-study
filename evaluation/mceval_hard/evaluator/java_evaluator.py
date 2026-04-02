from .evaluator import Evaluator
from pathlib import Path
import os, uuid, tempfile, subprocess

class JavaEvaluator(Evaluator):
    def __init__(self):
        super().__init__()
        self.container_id = f"java-container-{uuid.uuid4()}"
        self.container_image = "openjdk:17-alpine"
        self.extension = ".java"

        result = subprocess.run(f'docker run --name {self.container_id} -d {self.container_image} tail -f /dev/null', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error creating the container {self.container_image}")
        
        self._container_javatuples_path = "/usr/local/lib/javatuples-1.2.jar"
        filepath = os.path.join(os.path.dirname(__file__), "utils", "javatuples-1.2.jar")
        result = subprocess.run(f'docker cp {filepath} {self.container_id}:{self._container_javatuples_path}', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error copying the javatuples-1.2.jar to the container {self.container_id}")

    def __del__(self):
        result = subprocess.run(f'docker rm -f {self.container_id}', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error removing the container {self.container_id}")


    # Override evaluate method for Java. 
    # We post-process the code to ensure that we can attach the main method containing the test cases.
    def evaluate(self, func: str, test: str, timeout: int = 60) -> bool:
        func = func.strip()[:-1].strip()[:-1]

        if 'class Problem' not in func:
             func = 'import java.util.*;\nimport java.lang.reflect.*;\nimport org.javatuples.*;\nimport java.security.*;\nimport java.math.*;\nimport java.io.*;\nimport java.util.stream.*;\nclass Problem {\n' + func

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
        
    def eval_script(self, path, timeout = 60):
        """
        Implementation adapted from the MultiPL-E project (https://github.com/nuprl/MultiPL-E)
        """

        sys_env = os.environ.copy()
        javatuples_path = Path(self._container_javatuples_path)

        sys_env["CLASSPATH"] =  f"{javatuples_path}"

        stdout_output, stderr_output = "", ""
        with tempfile.TemporaryDirectory() as outdir:
            try:
                output = subprocess.run(["docker", "exec", self.container_id, "javac", "-cp", self._container_javatuples_path, 
                         "-encoding", "UTF8", "-d", outdir, path], env=sys_env, capture_output=True, timeout=timeout)
                
                stdout_output = output.stdout.decode('utf-8')
                stderr_output = output.stderr.decode('utf-8')
                if output.returncode != 0:
                    status = "SyntaxError"
                else:
                    result = subprocess.run(["docker", "exec", self.container_id, "java", "-ea", "-cp", f"{outdir}:{javatuples_path}", "Problem"], env=sys_env, capture_output=True, timeout=timeout)
                    stdout_output = result.stdout.decode('utf-8')
                    stderr_output = result.stderr.decode('utf-8')
                    if result.returncode != 0:
                        if "SyntaxError" in stderr_output:
                            status = "SyntaxError"
                        else:
                            status = "Exception"
                    else:
                        status = "OK"
                returncode = output.returncode
            except subprocess.TimeoutExpired as exc:
                status = "Timeout"
                output = exc
                stderr_output = "Timeout error"
                returncode = -1
            except subprocess.CalledProcessError as exc:
                status = "Exception"
                returncode = exc.returncode
                output = exc
            except Exception as e:
                status = "Exception"
                returncode = -1
                output = e
            
        # Remove eventual ghost processes (command from https://stackoverflow.com/questions/32913424/how-to-get-all-process-ids-without-ps-command-on-linux)
        find_pids_command = 'for prc in /proc/*/cmdline; do (printf "$prc "; cat -A "$prc") | sed "s/\^@/ /g;s|/proc/||;s|/cmdline||"; echo; done'
        pids_result = subprocess.run(['docker', 'exec', self.container_id, 'bash', '-c', find_pids_command], capture_output=True)
        pid_lines = pids_result.stdout.decode('utf-8') if pids_result.stdout else ""
        for line in pid_lines.split('\n'):
            if 'java' in line or 'javac' in line:
                pid = line.split(' ')[0]
                subprocess.run(['docker', 'exec', self.container_id, 'bash', '-c', f'kill -9 {pid}'], capture_output=True)
            
        return {
            "status": status,
            "exit_code": returncode,
            "stdout": stdout_output,
            "stderr": stderr_output,
        }
