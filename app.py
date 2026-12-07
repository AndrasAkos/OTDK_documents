import os
import sys
from io import StringIO
from flask import Flask, render_template, request, jsonify, redirect, flash, send_file
import threading
from pathlib import Path
from datetime import datetime
import shutil
import time
import json
from colorama import Fore,init
import subprocess
import platform
from flask_socketio import SocketIO, send
import signal
import base64
import cv2
import traceback


#:Colorama initialization for colord console output
init(autoreset=True)
os.environ['TERM'] = 'xterm-256color'


app = Flask(__name__)
app.secret_key = '12345'


socketio = SocketIO(app, cors_allowed_origins="*")

current_thread_lock = threading.Lock()
global_env = {} #: Global dictionary to persist variables across code executions on the userside
current_thread = None  #: Global variable to manage the current running thread for general accesig



#: Create the directory if it doesn't exist
def create_directory(path):
    try:
        if not os.path.exists(path):
            os.makedirs(path)
            
    except OSError as e:
        print(f"Failed to create directory {path}: {str(e)}")



#: Folder for uploaded files
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)),'uploaded_files')  #: Construct the full path to the Folder
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
create_directory(UPLOAD_FOLDER) 

#: Temporary files folder
TEMP_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)),'temp') 
app.config['TEMP_FOLDER'] = TEMP_FOLDER
create_directory(TEMP_FOLDER)

#: Folder for image files
IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)),'images') 
app.config['IMAGES'] = IMAGES
create_directory(IMAGES)

#: Folder for static files (CSS, JS)
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)),'static') 
app.config['STATIC'] = STATIC
create_directory(STATIC)


#: Folder for HTML templates
TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)),'templates') 
app.config['TEMPLATES'] = TEMPLATES
create_directory(TEMPLATES)
    
#: Folder for other file types
OTHERS = os.path.join(os.path.dirname(os.path.abspath(__file__)),'others') 
app.config['OTHERS'] = OTHERS
create_directory(OTHERS)

#: Folder for Log files
LOGFILE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)),'logfiles') 
app.config['LOGFILE_FOLDER'] = LOGFILE_FOLDER
create_directory(LOGFILE_FOLDER)

#: Folder for Interfaces files
INTERFACES = os.path.join(STATIC,'Interfaces') 
app.config['Interfaces'] = INTERFACES
create_directory(INTERFACES)

#: Folder for AImodels
AIMODELS = os.path.join(STATIC,'AImodels') 
app.config['AImodels'] = AIMODELS
create_directory(AIMODELS)
global_env['AIMODELS'] = AIMODELS  #: Store the path in the global_env dictionary for users to access

#: File path for the automatic app.py replacer 
REPLACER_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),'replacer.py')


#: add the socketio instance to the global environment so users also can us it in their program
global_env["socketio"] = socketio



#: Load system parameters from an JSON file
def load_system_parameters():
    #: Construct the full path to the Folder
    system_parameters_path = os.path.join(app.config['STATIC'],'system_parameters.json')

    #: Check if the JSON file exists at the specified path
    if os.path.exists(system_parameters_path):
        with open(system_parameters_path, 'r') as file:
            try:
                #: Load the JSON data into Python variable
                data = json.load(file)
                #: Chacnk if the neccesery files are present
                required_keys = ['Variable', 'parameters', 'AutoRun']
                if not all(key in data for key in required_keys):
                    raise KeyError("Missing expected keys in JSON data.")
            except json.JSONDecodeError as err:
                print(f"Error loading JSON: {err}")
        #: Iterate over each key-value pair in the loaded JSON data
        for key, value in data['Variable'].items():
            #: Store each key-value pair in the global_env dictionary for users to access
            global_env[key] = value
        for key, value in data['parameters'].items():
            #: Store each key-value pair in the global dictionary
            globals()[key] = value
        #: Store the AutoRun values in the global dictionary it will run them on start
        globals()["AutoRun"] = data['AutoRun']
        print(f"{Fore.CYAN}All system parameters have been loaded")
        return
    else:
        print(f"{Fore.RED}WARNING: File not found: {system_parameters_path}")

#: Helper function to handle imports in the user code
def handle_imports(code, global_env):
    for line in code.splitlines():
        if line.startswith("import") or line.startswith("from"):
            try:
                OutputData("Attempting to import "+line.split()[1]+"\n")
                exec(line, global_env)
            except ImportError as e:
                try:
                    OutputData("Attempting to download "+line.split()[1]+"\n")
                    subprocess.run(["py", "-m", "pip", "install", line.split()[1]])
                    exec(line, global_env)
                except:
                    OutputData(f"Error importing module: {e}\n")
                    raise ImportError(f"Error importing module: {e}")
            

def run_code_in_thread(code, global_env, Source):
    result = StringIO()      #: Initialize StringIO here to capture the output
    stop_monitor = threading.Event() #: Event to signal the monitor thread to stop
    lock = threading.Lock()  #: A lock to synchronize access to the StringIO buffer

    def monitor_output():
        last_output = ""
        while not stop_monitor.is_set():
            result.seek(0)
            current_output = result.read()
            if current_output != last_output:
                new_output = current_output[len(last_output):]
                socketio.emit('Continue_Output', new_output)  #: Emit the output in realtime to the client
                last_output = current_output
            time.sleep(0.1) 

    monitor_thread = threading.Thread(target=monitor_output)
    monitor_thread.start()

    try:
        #: Handle imports separately to persist them across runs
        handle_imports(code, global_env)

        LogTime()
        OutputData("Imports handled successfully.\n")
        
        sys.stdout = result  
        sys.stderr = result
        
        #: Execute the code
        exec(code, global_env)
        
    except Exception as e:
        with lock:  #: Lock to prevent other threads from modifying StringIO
            exc_type, exc_value, exc_tb = sys.exc_info()  # Get exception info
            #: Get the line number where the exception occurred
            line_number = exc_tb.tb_lineno  #: This is the line number of the error
            error_message = f"Error occurred at line {line_number}: {str(e)}\n"
            traceback.print_tb(exc_tb) #:  # Write the error message
            sys.stderr.write(traceback.extract_tb(exc_tb))
            traceback.print_tb(exc_tb, file = sys.stdout)
            sys.stderr.write(error_message)
            sys.stderr.flush()
        OutputData(f"Error occurred at line {line_number}: {str(e)}\n")
        
    finally:
        stop_monitor.set()  #: Signal the monitor thread to stop
        monitor_thread.join()  #: Wait for monitor thread to finish

        with lock:  #: Lock to ensure thread-safe access to StringIO
            result.seek(0)
            sys.stdout.flush()
            sys.stderr.flush()

            output = result.getvalue()  #: Capture final output

            if output:
                socketio.emit('New_Output', '')
                OutputData(Source)
                
                #: Log the code that's finished runnin
                socketio.emit('Continue_Output', 'Imports handled successfully.\n')
                OutputData(output)

        OutputData("Code finished\n\n\n")
        result.close()



#: Function to emit output data to the client and log it
def OutputData(Data):
    socketio.emit('Continue_Output', Data)
    LOG.write(Data)
    LOG.flush()

#: Function to log the time of execution
def LogTime():
    LOG.write(str(datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))+"\n")
    LOG.flush()
    
#: Function to start running code
def start_code_execution(code, Source):
    global current_thread
    with current_thread_lock:
        #: Create a new thread to run the code
        current_thread = threading.Thread(target=run_code_in_thread, args=(code, global_env, Source))
        current_thread.start()

#: Function to clean up old backup ZIP files and Logs
def cleanup():
    folder_path = Path(os.path.dirname(os.path.abspath(__file__)),'backups')
    #: Get a list of all ZIP files in the folder, sorted by modification time
    zip_files = sorted(folder_path.glob('backup_*.zip'), key=os.path.getmtime, reverse=True)
    #: Keep only the last BACKUP_LIMIT or 7 ZIP files
    files_to_delete = zip_files[globals().get('BACKUP_LIMIT', 7):]

    folder_path = Path(os.path.dirname(os.path.abspath(__file__)),'logfiles')
    #: Get a list of all ZIP files in the folder, sorted by modification time
    zip_files = sorted(folder_path.glob('Log*.txt'), key=os.path.getmtime, reverse=True)
    #: Keep only the last LOG_LIMIT or 7 ZIP files
    files_to_delete += zip_files[globals().get('LOG_LIMIT', 7):] 

    #: Delete the older Files files
    for file in files_to_delete:
        print(f'Deleted: {file}')
        os.remove(file)
    print(f"{Fore.CYAN}Cleanup complete.")



#: The source folders that need to be backed up
source_folders = [
    STATIC,
    TEMPLATES,
    UPLOAD_FOLDER,
    OTHERS,
    IMAGES,
    LOGFILE_FOLDER
]

#: Define the backup directories where the files will be saved
backup_directories = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)),'backups')
]


#: Function to create a backup of the source folders
def create_backup():
    current_time = datetime.now().strftime("%Y-%m-%d_%H_%M")
    backup_folder_name = f"backup_{current_time}"
    temp_backup_folder = os.path.join(TEMP_FOLDER, backup_folder_name) #: Name for the backup folder
    
    os.makedirs(temp_backup_folder, exist_ok=True) #: Create temporary backup folder
    
    for source_folder in source_folders:
        #: Copy each source folder into the temporary backup folder
        folder_name = os.path.basename(source_folder.rstrip('/\\'))
        destination_folder = os.path.join(temp_backup_folder, folder_name)
        shutil.copytree(source_folder, destination_folder) #: Copy the folder and its contents
    
    for backup_directory in backup_directories:
        #: Ensure the backup directory exists
        os.makedirs(backup_directory, exist_ok=True)

        #: Create the zip file in the backup directory
        zip_file_path = os.path.join(backup_directory, f"{backup_folder_name}.zip")
        shutil.make_archive(zip_file_path.replace('.zip', ''), 'zip', temp_backup_folder)
        print(f"{Fore.CYAN}Backup completed successfully. Zip file saved as: {zip_file_path}")
    
    shutil.rmtree(temp_backup_folder) #: Remove the temporary backup folder
    print(f"{Fore.CYAN}Temporary backup folder removed.")
    print(f"{Fore.CYAN}All backups completed successfully.")


global_env['stop_event'] = threading.Event()

@socketio.on('stop')
def stop(stop):
    global current_thread
    #: Signal the thread to stop
    global_env['stop_event'].set()

    #: Wait for the thread to complete
    if current_thread is not None:
        current_thread.join()
        current_thread = None  #: Reset the thread variable
    global_env['stop_event'].clear()


#: Route for file upload
@socketio.on('upload')
def upload_file(data):
    try:
        #: Get file binary and name
        file_data = data['file']
        file_name = data['filename']

        #: Determine directory based on file extension
        file_extension = os.path.splitext(file_name)[1].lower()
        if file_extension in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            directory = app.config['IMAGES']
        elif file_extension in ['.css', '.js', '.json']:
            directory = app.config['STATIC']
        elif file_extension in ['.html']:
            directory = app.config['TEMPLATES']
        elif file_extension in ['.py']:
            directory = app.config['UPLOAD_FOLDER']
        elif file_extension in ['.pt']:
            directory = app.config['AImodels']
        else:
            directory = app.config['OTHERS']

        #: Ensure the directory exists
        os.makedirs(directory, exist_ok=True)

        #: Save the file
        file_path = os.path.join(directory, file_name)
        with open(file_path, 'wb') as f:
            f.write(file_data)

        if file_extension in ['.py']:
            #: Get all files in the upload folder for rendering
            files = os.listdir(app.config['UPLOAD_FOLDER'])

            #: Emit the updated list of files
            socketio.emit('update_file_list', {'files': files})
    except Exception as e:
        socketio.emit('file_upload_error', {'error': str(e)})

#: Route for uploading AI models
@app.route('/upload-pt', methods=['POST'])
def upload_pt_file():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file part'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No selected file'}), 400

    if not file.filename.endswith('.pt'):
        return jsonify({'status': 'error', 'message': 'Invalid file type'}), 400

    save_path = os.path.join(app.config['AImodels'], file.filename)
    os.makedirs(app.config['AImodels'], exist_ok=True)
    file.save(save_path)

    return jsonify({'status': 'success', 'filename': file.filename})

#: Route for running code from the console
@socketio.on('run_code')
def run_code(data):
    code = data['code']

    #: Show what is currently running in the console
    console_output = f'Running command:\n'
    socketio.emit('New_Output', console_output)
    #: Run the code in a thread
    start_code_execution(code, console_output)

#: Route for running uploaded files
@socketio.on('run_file')
def handle_run_file(data):
    filename = data['filename']
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if os.path.exists(filepath):
        with open(filepath, 'r') as file:
            code = file.read()
        console_output = f'Running file: {filename}\n'
        socketio.emit('New_Output', console_output)

        #: Run the file's code in a thread
        start_code_execution(code, console_output)
    else:
        socketio.emit('New_Output', 'File not found!')


#: Route for deleting files
@app.route('/delete_file', methods=['POST'])
def delete_file():
    filename = request.form.get('filename')
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return jsonify({'result': 'File deleted successfully!'})
    else:
        return jsonify({'result': 'File not found!'})

#: Route for saving interfaces
@socketio.on('saveInterface')
def saveInterface(data):
    interface_name = os.path.join(INTERFACES, data["name"])
    if not os.path.exists(interface_name):
        interface_name = os.path.join(INTERFACES, "interface1.json")
    if os.path.exists(interface_name):
        with open(interface_name, 'w') as json_file:
            json.dump(data["holderData"], json_file, indent=4)  


@socketio.on('getval') 
def getval(data):
    values = {}
    for d in data:
        if d in global_env:
            values[d] = global_env[d]
        else:
            values[d] = 0
    socketio.emit("values",values)

#: sending back the requested values
@socketio.on('req')
def handle_generic_request(data):
    
    key = data.get('key')
    if key:
        try:
            return str(eval(key, global_env))
        except Exception as e:
            return f"Error: {e}"
    else:
        return 0

#: Route for sending requested images
@socketio.on('reqimg')
def handle_image_request(data):

    key = data.get('key')
    if key in global_env:
        if global_env[key] is not None:
            try:
                _, img = cv2.imencode('.jpg', global_env[key]) 
                encoded_string = base64.b64encode(img).decode('utf-8')

                return encoded_string
            except Exception as e:
                socketio.emit('error', str(e))
                return 0
        else:
            return 0
    else:
        return 0

#: Route for setting values
@socketio.on('setval') 
def setval(data):
        for key, value in data.items():
            global_env[key] = value if value else 0


#: Route for the main page
#: Upload files (Images, HTML, CSS ,JS ,PY)
#: Console
@app.route('/')
def index():
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template('index.html', files=files)

#: Route for About page
@app.route('/about')
def about():
    return render_template('about.html')


global lastinterface
lastinterface = "interface1.json"
#: Route for Page1
#: Interface
@app.route('/Page1')
def Page1():
    global lastinterface
    content2 = ""
    selinterface = request.args.get('interface', None)
    if selinterface is None:
        selinterface = lastinterface
        if not os.path.exists(os.path.join(INTERFACES, selinterface)):
            interface_files = sorted([ f for f in os.listdir(INTERFACES) if f.endswith('.json')])
            selinterface = interface_files[0]



    lastinterface = selinterface



    interface_name = os.path.join(INTERFACES,selinterface)# Get interface from URL or use default
    try:
        with open(interface_name, 'r') as json_file:
            data2 = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError):
        try:
            with open(os.path.join(INTERFACES,"interface1.json"), 'r') as json_file:
                data2 = json.load(json_file)
        except Exception as e:
            socketio.emit('error', str(e))
            return render_template('about.html')
    
    else: 
        for data in data2:
            content2 += f'<div class="{data["className"]}" id="{data["id"]}" variable="{data["variable"]}" style="'
            content2 += f'position: absolute; left: {int(data["col"])*163.438+12+int(data["col"])*5}px; '
            content2 += f'top: {int(data["row"])*163.438+100+int(data["row"])*5}px; '
            content2 += f'width: {int(data["width"])*163.438+5*(int(data["width"])-1)-2}px; '
            content2 += f'height: {int(data["height"])*163.438+5*(int(data["height"])-1)-3}px;">'

            if data["className"] == "block led":
                content2 += render_template('bulb.html', variable=data["variable"])
            elif data["className"] == "block value":
                content2 += render_template('value.html', variable=data["variable"])
            elif data["className"] == "block potentiometer":
                content2 += render_template('potentiometer.html', variable=data["variable"], min=data["min"], max=data["max"])
            elif data["className"] == "block graph":
                content2 += render_template('graph.html', variable=data["variable"])
            elif data["className"] == "block imagebox":
                content2 += render_template('imagebox.html', variable=data["variable"])
            elif data["className"] == "block button":
                content2 += render_template('button.html', ButtonTaskSelection=data["ButtonTaskSelection"], ButtonProgramSelection=data["ButtonProgramSelection"], ButtonCommandLine=data["ButtonCommandLine"])
            
            content2 += "</div>"

        return render_template('page1.html', content2=content2, filenames=os.listdir(app.config['Interfaces']),interface=selinterface)

#: Route for Page1 editor
#: Interface editor
@app.route('/Page1editor')
def Page1editor():
    global lastinterface
    selinterface = request.args.get('interface', None)
    if selinterface is None:
        selinterface = lastinterface
        if not os.path.exists(os.path.join(INTERFACES, selinterface)):
            interface_files = sorted([ f for f in os.listdir(INTERFACES) if f.endswith('.json')])
            selinterface = interface_files[0]



    lastinterface = selinterface
    interface_path = os.path.join(INTERFACES,selinterface)

    if not os.path.exists(interface_path):
        with open(interface_path, 'w') as f:
            json.dump({}, f, indent=4)
        return render_template('Page1editor.html', filenames=os.listdir(app.config['Interfaces']), data=json.dumps({}),Programs = os.listdir(app.config['UPLOAD_FOLDER']),interface=selinterface)

    try:
        with open(interface_path, 'r') as json_file:
            data = json.load(json_file)  # Load JSON data
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}  # If file not found or invalid, use an empty array
    
    return render_template('Page1editor.html', filenames=os.listdir(app.config['Interfaces']), data=json.dumps(data),Programs = os.listdir(app.config['UPLOAD_FOLDER']),interface=selinterface)

#: deleting interfaces
@socketio.on('deleteInterface')
def deleteInterface(data):
    interface_name = os.path.join(INTERFACES, data["name"])
    if os.path.exists(interface_name):
        os.remove(interface_name)
    else:
        socketio.emit('error', 'Interface file not found.')

#: Route for Page2
#: App.py updater
@app.route('/Page2')
def Page2():
    return render_template('page2.html')


#: Route for uploading app.py
@app.route('/upload_app', methods=['POST'])
def upload_app():
    #: Check if the file is present in the request
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)

    #: Retrieve the uploaded file
    file = request.files['file']

    #: If the file is present, save it
    if file:
        #: Save the uploaded file to the temp folder
        filepath = os.path.join(app.config['TEMP_FOLDER'], file.filename)
        file.save(filepath)
        #: Start a new thread to run the replaceapp function in the background
        thread = threading.Thread(target=replaceapp)
        thread.start()

        #: Return a JSON response containing the file name and file path
        return jsonify({'filename': file.filename, 'filepath': filepath})
    else:
        flash('No selected file')
        return redirect(request.url)
    
def replaceapp():
    #: Short delay to ensure any pending operations complete
    time.sleep(0.2)

   #: Clear the terminal: use 'clear' for Linux/Unix systems and 'cls' for Windows
    system = platform.system()
    if system == "Windows":
        os.system('cls')
    elif system == "Linux":
        os.system('clear')
    else:
        print(f"{Fore.RED}WARNING:system is not suported")

    #: Start the replacer file using a subprocess 
    subprocess.Popen(["python", REPLACER_FILE_PATH])
    os.kill(os.getpid(), signal.SIGINT)

@socketio.on('message')
def handle_message(msg):
    print(f'Received message: {msg}')
    send(f'Echo: {msg}')  #: Send a response back to the client

#: Functoon to dowload data from the server
@app.route('/download')
def download():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py') 
    return send_file(path, as_attachment=True)

#: Function to shutdown the server
@app.get('/shutdown')
def shutdown():
    shutdown_server()
    return 'Server shutting down...'

if __name__ == '__main__':
    #: Load system parameters from a configuration file
    load_system_parameters()
    app.config['TEMPLATES_AUTO_RELOAD'] = globals().get('TEMPLATES_AUTO_RELOAD', True)
    #: Ensure backup is created before the application starts
    create_backup()
    

    logfile = "Log " + str(datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
    logfile = os.path.join(LOGFILE_FOLDER,logfile+".txt")
    try:
        LOG = open(os.path.join(LOGFILE_FOLDER,logfile), "x")
    except Exception as e:
        socketio.emit("error",str(e))
        LOG = open(os.path.join(LOGFILE_FOLDER,"Log error with date.txt"), "a")
    
    #: Clean up any temporary or unwanted files before starting the application
    cleanup()

    time.sleep(1)

    for key, value in globals()["AutoRun"].items():
        for p in value:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], str(p))
            if os.path.exists(filepath):
                with open(filepath, 'r') as file:
                    code = file.read()
                #: Redirect stdout and stderr to silence output
                original_stdout = sys.stdout
                original_stderr = sys.stderr
                sys.stdout = open(os.devnull, 'w')
                sys.stderr = open(os.devnull, 'w')
                try:
                    LOG.write("Runing file" + str(p) + "\n")
                    LogTime()
                    LOG.flush()
                    exec(code, global_env)
                finally:
                    #: Restore stdout and stderr
                    sys.stdout.close()
                    sys.stderr.close()
                    sys.stdout = original_stdout
                    sys.stderr = original_stderr
    #: Wait for 1 second to ensure everything is initialized properly
    time.sleep(1)

    #: Start the Flask application, making it accessible from any IP on port 5000
    app.run(host='0.0.0.0' , port=globals().get('PORT', 5000),debug=globals().get('DEBUG_MODE', False) ) # type: ignore defined in system_parameters

