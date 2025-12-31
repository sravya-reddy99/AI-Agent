import os
# from config import CHARACTER_LIMIT
from google.genai import types

CHARACTER_LIMIT = 10000
def get_file_content(working_directory, file_path):
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        working_dir_abs = os.path.normpath(os.path.join(project_root, working_directory))
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        if not os.path.isfile(target_dir):
            raise RuntimeError(f'Error: File not found or is not a regular file: "{target_dir}"')

        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            raise RuntimeError(f'Error: Cannot read "{target_dir}" as it is outside the permitted working directory')
        
        with open(target_dir, "r") as f:
            file_content = f.read(CHARACTER_LIMIT)
            # After reading the first MAX_CHARS...
            if f.read(1):
                file_content += f'[...File "{target_dir}" truncated at {CHARACTER_LIMIT} characters]'
            print(file_content)
            return file_content
        
    except Exception as e: 
        error_msg =  f'Error: {e}'
        print(error_msg)
        return error_msg

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads file content with character limit",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file relative to working directory"
            ),
        },
        required=["file_path"]
    )
)