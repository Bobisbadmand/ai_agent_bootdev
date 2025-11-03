import os
import config
import subprocess
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        abs_working = os.path.abspath(working_directory+os.sep)
        if directory == ".":
            endingSymbol = ""
        else:
            endingSymbol = os.sep
        target_directory = os.path.abspath(os.path.join(abs_working,directory))
        
    # print("printing target directory " + target_directory)
        if not target_directory.startswith(abs_working + endingSymbol):
            return(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        
        if not os.path.isdir(target_directory):
            return(f'Error: "{directory}" is not a directory')
        
        directoryList = os.listdir(target_directory)
        directoryinfomation = []
        for i in directoryList:
            currentItemAbsPath = os.path.abspath(os.path.join(target_directory,i))
            fileCheck = os.path.isdir(currentItemAbsPath)
            sizeCheck = os.path.getsize(currentItemAbsPath)
            directoryinfomation.append(f"{i}: file_size={sizeCheck} bytes, is_dir={fileCheck}")

        #print("\n".join(directoryinfomation))
        
        return "\n".join(directoryinfomation)   
    except Exception as e:
        return f"Error {str(e)}"
    

def get_file_content(working_directory, file_path):
    try:
        abs_working = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

        if not abs_file_path.startswith(abs_working + os.sep):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            f'Error: File not found or is not a regular file: "{file_path}"'

        with open(abs_file_path, "r") as file:
            file_contents_string = file.read(config.get_file_content_MaxRead)

        if len(file_contents_string) == config.get_file_content_MaxRead:
            file_contents_string = file_contents_string + f'[...File "{file_path}" truncated at 10000 characters]'

        return file_contents_string

    except Exception as e:
        return f"Error {str(e)}"
    

def write_file(working_directory, file_path, content):
    try:
        abs_working = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

        if not abs_file_path.startswith(abs_working + os.sep):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            directoryToCreate = os.path.dirname(abs_file_path)
            os.makedirs(directoryToCreate, exist_ok=True)

        with open(abs_file_path, "w") as file:
            file.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        
    except Exception as e:
        return f"Error {str(e)}"
    
def run_python_file(working_directory, file_path, args=[]):
    try:
        abs_working = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

        if not abs_file_path.startswith(abs_working + os.sep):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(abs_file_path):
            return f'Error: File "{file_path}" not found.'

        if not abs_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        command = ["python", abs_file_path] + args

        completed_process = subprocess.run(
            command,
            cwd=abs_working,          # Set the working directory
            timeout=30,               # Timeout in seconds
            capture_output=True,      # Capture stdout and stderr
            text=True                 # Decode bytes to string
        )

        completed_process_output_results = []

        # Include stdout if present
        if completed_process.stdout:
            completed_process_output_results.append(f"STDOUT: {completed_process.stdout.strip()}")

        # Include stderr if present
        if completed_process.stderr:
            completed_process_output_results.append(f"STDERR: {completed_process.stderr.strip()}")

        # Include exit code if non-zero
        if completed_process.returncode != 0:
            completed_process_output_results.append(f"Process exited with code {completed_process.returncode}")

        # If no output was produced at all
        if not completed_process_output_results:
            return "No output produced."

        # Combine all output parts
        return "\n".join(completed_process_output_results)


    except subprocess.TimeoutExpired:
        return "Error: Execution timed out after 30 seconds"
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Gets the contents of a file. Will return the first 10000 characters of the file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the file wanting to get the contents of, relative to the working directory. Must be provided",
            ),
        },
        required=["file_path"]
    ),
)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=f"Runs the specified python file. Accepts arguments, which can pass into the python file on run.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the file wanting execute, relative to the working directory. Must be provided",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The arguments that are to be passed into the python file. Optional, as not all python files require args to run.",
                items=types.Schema(type=types.Type.STRING))
        },
        required=["file_path"]
    ),
)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes the specified contents to a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path of the file to write to, within the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that will be written to a file. It will completely overwrite anything within the file.")
        },
        required=["file_path", "content"]
    ),
)


def call_function(function_call_part, verbose=False):
    
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    
    function_name = function_call_part.name
    print(f"printing function name: {function_name}")
    call_args = dict(function_call_part.args)
    call_args["working_directory"] = "./calculator"
    print(f"printing call_args {call_args}")

    function_to_call = config.available_python_functions[function_call_part.name]

    try:
        result = function_to_call(**call_args)
        return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result},
            )
        ],
        )
    except Exception as e:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
