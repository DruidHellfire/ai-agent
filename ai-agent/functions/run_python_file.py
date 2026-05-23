import os
import subprocess
import sys

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if os.path.commonpath([working_dir_abs, target_file]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = [sys.executable, os.path.abspath(target_file)]
        if args:
            command.extend(args)
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, cwd=working_dir_abs)
        if result.returncode != 0:
            return_code = f"Process exited with code {result.returncode}"
            if not result.stdout.strip() and not result.stderr.strip():
                return_code += f"No output produced"
            else:
                return_code += f"STDOUT: {result.stdout.strip()}, STDERR: {result.stderr.strip()}"
            return return_code
        else:
            return f"STDOUT: {result.stdout.strip()}\nSTDERR: {result.stderr.strip()}"
    except Exception as e:
        return f'Error: executing Python file: {e}'