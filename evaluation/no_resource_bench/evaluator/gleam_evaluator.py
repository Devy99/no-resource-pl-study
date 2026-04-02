from .evaluator import Evaluator

import os, uuid, subprocess

"""
Implementation adapted from Reflexion repository: https://github.com/noahshinn/reflexion
"""

class GleamEvaluator(Evaluator):
    def __init__(self):
        super().__init__()
        self.container_id = f"gleam-container-{uuid.uuid4()}"
        self.container_image = "ghcr.io/gleam-lang/gleam:v1.9.1-erlang"
        self.extension = ".gleam"

        self.template_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'utils', 'gleam_project_dir'))
        result = subprocess.run(f'docker run --name {self.container_id} -d {self.container_image} tail -f /dev/null', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error creating the container {self.container_image}")

    def __del__(self):
        result = subprocess.run(f'docker rm -f {self.container_id}', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error removing the container {self.container_id}")
    
    def evaluate(self, func: str, tests: list, timeout: int = 60) -> bool:
        """
        Evaluates the implementation on the benchmark tests.
        """
        
        statuses, outputs = [], []
        for test in tests:
            code = f"""{func}

{test}
        """

            if "import gleam/io" not in code:
                code = "import gleam/io\n" + code

            filename = self.create_copy_script(code)
            output = self.eval_script(filename, timeout)
            formatted_output = self._format_output(output)

            status = None
            if output["status"] == "OK":
                status = True
            else:
                status = False
            
            statuses.append(status)
            outputs.append({
                    "test": test,
                    "output": formatted_output,
                    "status": status
                })
            
        return statuses, outputs
        
    def eval_script(self, path, timeout = 60):
        """
        Implementation adapted from the MultiPL-E project (https://github.com/nuprl/MultiPL-E)
        """

        stdout_output, stderr_output = "", ""
        command = "gleam"
        try: 
            dir_name = "project_dir"

            # Copy template directory to container if not already present
            check_dir = subprocess.run(['docker', 'exec', self.container_id, 'test', '-d', dir_name])
            if check_dir.returncode != 0:
                cp_dir_output = subprocess.run(['docker', 'cp', self.template_path, f'{self.container_id}:{dir_name}'], capture_output=True)
                
                if cp_dir_output.returncode != 0:
                    print(f"Error copying template directory: {cp_dir_output.stderr.decode('utf-8')}")
                    return None
            
            cp_output = subprocess.run(['docker', 'exec', self.container_id, 'cp', path, f'{dir_name}/src/project_dir.gleam'], capture_output=True)
            if cp_output.returncode != 0:
                print(f"Error copying file to project_dir: {cp_output.stderr.decode('utf-8')}")
                return None

            output = subprocess.run(['docker', 'exec', self.container_id, 'bash', '-c', f'cd {dir_name} && gleam run --no-print-progress'], capture_output=True, timeout=timeout)
            stdout_output = output.stdout.decode('utf-8')
            stderr_output = output.stderr.decode('utf-8')

            if output.returncode != 0:
                if "Syntax error" in stderr_output:
                    status = "SyntaxError"
                elif "failed:" in stderr_output and 'panic' in stderr_output:
                    status = "AssertionError"
                else:
                    status = "Exception"
            else:
                status = "OK"
            returncode = output.returncode
        except subprocess.TimeoutExpired as exc:
            status = "Timeout"
            output = exc
            returncode = -1
        except subprocess.CalledProcessError as exc:
            status = "Exception"
            returncode = exc.returncode
            output = exc
        
        # Remove eventual ghost processes (command from https://stackoverflow.com/questions/32913424/how-to-get-all-process-ids-without-ps-command-on-linux)
        find_pids_command = 'for prc in /proc/*/cmdline; do (printf "$prc "; cat -A "$prc") | sed "s/\^@/ /g;s|/proc/||;s|/cmdline||"; echo; done'
        pids_result = subprocess.run(['docker', 'exec', self.container_id, 'bash', '-c', find_pids_command], capture_output=True)
        pid_lines = pids_result.stdout.decode('utf-8') if pids_result.stdout else ""
        for line in pid_lines.split('\n'):
            if command in line:
                pid = line.split(' ')[0]
                subprocess.run(['docker', 'exec', self.container_id, 'bash', '-c', f'kill -9 {pid}'], capture_output=True)

        return {
            "status": status,
            "exit_code": returncode,
            "stdout": stdout_output,
            "stderr": stderr_output,
        }
