import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        working_dir_abs = os.path.normpath(os.path.join(project_root, working_directory))
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            raise RuntimeError(f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory')
        
        if not os.path.isfile(target_dir):
            raise RuntimeError(f'Error: "{file_path}" does not exist or is not a regular file')
        
        if not file_path.endswith(".py"):
            raise RuntimeError(f'Error: "{file_path}" is not a Python file')
        
        command = ["python", target_dir]
        if args:
            command.extend(args)
        
        process_obj = subprocess.run(command, cwd=working_dir_abs, capture_output= True, text=True, timeout=30)
        
        output = []
        if process_obj.returncode != 0:
            output.append(f"Process exited with code {process_obj.returncode}")

        if not process_obj.stdout and not process_obj.stderr:
            output.append("No output produced")
        elif process_obj.stdout:
            output.append("STDOUT: "+ process_obj.stdout)
        elif process_obj.stderr:
            output.append("STDERR: "+ process_obj.stderr)
        print("\n".join(output))
        return ("\n".join(output))

    except Exception as e:   
        error_msg =  f'{e}'
        print(error_msg)
        return error_msg

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=(
        "Executes a Python file located within the permitted working directory. "
        "Accepts optional arguments for the script. Captures output (STDOUT/STDERR) "
        "and prints the execution result. Script must be a .py file."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Path to the Python file to execute, relative to the working directory. "
                    "Must end with .py"
                ),
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description=(
                    "Optional list of command-line arguments passed to the Python script. "
                    "Example: ['--flag', 'value']"
                ),
            ),
        },
        required=["file_path"]
    ),
)