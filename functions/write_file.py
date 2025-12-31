import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        working_dir_abs = os.path.normpath(os.path.join(project_root, working_directory))
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            raise RuntimeError(f'Error: Cannot write to "{target_dir}" as it is outside the permitted working directory')
        
        if os.path.isdir(target_dir):
            raise RuntimeError(f'Error: Cannot write to "{target_dir}" as it is a directory')
        
        parent_dir = os.path.dirname(target_dir)
        os.makedirs(parent_dir, exist_ok=True)

        with open(target_dir, "w") as f:
            f.write(content)
            success_msg = f'Successfully wrote to "{target_dir}" ({len(content)} characters written)'            
            print(success_msg)
            return success_msg
        
    except Exception as e:   
        error_msg =  f'Error: {e}'
        print(error_msg)
        return error_msg

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description= (
         "Writes the given text content to a file located inside the permitted "
        "working directory. Creates parent directories if needed. Fails if the "
        "path is outside the working directory or points to a directory."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file relative to working directory"
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Text content to write into the file"
            ),
        },
        required=["file_path", "content"]
    )
)