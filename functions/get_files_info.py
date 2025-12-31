import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        working_dir_abs = os.path.normpath(os.path.join(project_root, working_directory))
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        lines= [f"Result for {target_dir} directory:"]

        if not os.path.isdir(target_dir):
            raise RuntimeError(f'Error: "{directory}" is not a directory')

        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            raise RuntimeError(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        
        directories = os.listdir(target_dir)
        for item in directories:
            item_path = os.path.join(target_dir, item)
            line = (
                f'  - {item}: '
                f'file_size={os.path.getsize(item_path)}, '
                f'is_dir={os.path.isdir(item_path)}'
            )
            lines.append(line)
        result = "\n".join(lines)
        print(result)
        return result
    except Exception as e:   
        error_msg =  f'Error: {e}'
        print(error_msg)
        return error_msg

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)