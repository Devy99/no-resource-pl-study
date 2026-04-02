from .evaluator import Evaluator
import os, uuid, subprocess

class LuaEvaluator(Evaluator):
    def __init__(self):
        super().__init__()
        self.container_id = f"lua-container-{uuid.uuid4()}"
        self.container_image = "lua"
        self.extension = ".lua"

        dockerfiles_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'utils'))
        subprocess.run(f'docker build -t {self.container_image} -f {dockerfiles_dir}/Lua.Dockerfile {dockerfiles_dir}', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        result = subprocess.run(f'docker run --name {self.container_id} -d {self.container_image} tail -f /dev/null', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error creating the container {self.container_image}")

    def __del__(self):
        result = subprocess.run(f'docker rm -f {self.container_id}', shell=True)
        if result.returncode != 0:
            raise Exception(f"Error removing the container {self.container_id}")
    
    def eval_script(self, path, timeout = 60):
        """
        Implementation adapted from the MultiPL-E project (https://github.com/nuprl/MultiPL-E)
        """
        stdout_output, stderr_output = "", ""
        command = "lua"
        try: 
            output = subprocess.run(['docker', 'exec', self.container_id, command, path], capture_output=True, timeout=timeout)
            stdout_output = output.stdout.decode('utf-8')
            stderr_output = output.stderr.decode('utf-8')

            if output.returncode != 0:
                if "expected" in stderr_output:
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

