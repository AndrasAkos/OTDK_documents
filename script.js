

// Handle file input changes to upload a file
// Listen for the 'file_uploaded' event from the server'
if(document.getElementById('file-input')){
document.getElementById('file-input').addEventListener('change', function () {
    const fileInput = this;
    const file = fileInput.files[0];

    if (!file) return;

    const reader = new FileReader();

    // Read file as ArrayBuffer
    reader.onload = function (event) {
        const fileContent = new Uint8Array(event.target.result);

        // Emit the file data and name via WebSocket
        socket.emit('upload', { file: fileContent, filename: file.name });
    };

    reader.readAsArrayBuffer(file);
});
}

function dropHandler(ev) {

    // Prevent default behavior (Prevent file from being opened)
    ev.preventDefault();

    // Ensure the dropped items are files
    if (ev.dataTransfer.items) {
        // Use DataTransferItemList interface to access the file(s)
        [...ev.dataTransfer.items].forEach((item, i) => {
            // If dropped items aren't files, reject them
            if (item.kind === "file") {
                const file = item.getAsFile();
                const fileExtension = file.name.split('.').pop().toLowerCase();

                if (fileExtension === 'pt') {
                    // Upload .pt via HTTP
                    const formData = new FormData();
                    formData.append('file', file);

                    fetch('/upload-pt', {
                        method: 'POST',
                        body: formData
                    })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === 'success') {
                            alert(`.pt file uploaded successfully: ${data.filename}`);
                        } else {
                            alert(`HTTP Upload Error: ${data.message}`);
                        }
                    })
                    .catch(err => {
                        console.error(err);
                        alert('HTTP upload failed');
                    });
                }
                else{
                const file = item.getAsFile();

                // Read file as ArrayBuffer (make sure we are reading it)
                const reader = new FileReader();
                reader.onload = function (event) {
                    const fileContent = new Uint8Array(event.target.result);
                    console.log('Sending file:', { filename: file.name });
                    // Emit the file data and name via WebSocket
                    socket.emit('upload', { file: fileContent, filename: file.name });
                };

                reader.readAsArrayBuffer(file);
                }
            }
        });
    } 
}


function dragOverHandler(ev) {

  // Prevent default behavior (Prevent file from being opened)
  ev.preventDefault();
}

socket.on('update_file_list', function (data) {
    const filesSection = document.getElementById('files');
    filesSection.innerHTML = ''; 
    data.files.forEach(function (file) {
        const listItem = document.createElement('li');
        listItem.innerHTML = `
        <div class="file-element">
            ${file}
            <button class="run-file" data-filename="${file}">Run</button>
            <button class="delete-file" data-filename="${file}">Delete</button>
        </div>
        `;
        filesSection.appendChild(listItem);
    });
});

// Handle file upload errors
socket.on('file_upload_error', function (data) {
    alert('File upload failed: ' + data.error);
});




// Handle running code from the console input
document.getElementById('run-code').addEventListener('click', function() {
    const code = document.getElementById('console-input').value;
    // Send the code to the server to execute it
    socket.emit('run_code', { code: code });
});

// Clear the console input and output
document.getElementById('clear-console').addEventListener('click', function() {
    document.getElementById('console-input').value = '';
    document.getElementById('console-output').innerText = '';
});

// Handle clicks on the file list for running or deleting files
// Click event listener for files
document.getElementById('files').addEventListener('click', function(event) {
    if (event.target.classList.contains('run-file')) {
        const filename = event.target.getAttribute('data-filename');
        
        // Emit a socket event to run the specified file
        socket.emit('run_file', { filename: filename });
    }

    // Delete the selected file if the 'Delete' button is clicked
    if (event.target.classList.contains('delete-file')) {
        const filename = event.target.getAttribute('data-filename');
        // Send a request to delete the specified file
        fetch('/delete_file', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `filename=${encodeURIComponent(filename)}` // Encode the filename for URL
        }).then(response => response.json()).then(data => {
            event.target.parentElement.remove();
        }).catch(error => console.error('Error:', error));
    }
});

document.getElementById('stop-btn').addEventListener('click', function() {
    socket.emit('stop', {stop:"stop"});
});





socket.on('New_Output', function(msg) {
    document.getElementById('console-output').innerText = msg;
    document.getElementById('console-output').scrollTop = document.getElementById('console-output').scrollHeight;
});
socket.on('Continue_Output', function(msg) {
    document.getElementById('console-output').innerText = document.getElementById('console-output').innerText + msg;
    document.getElementById('console-output').scrollTop = document.getElementById('console-output').scrollHeight;
});


// List of Python keywords or any commands you want to suggest
const suggestionsList = [
    // Python Keywords
    'False', 'await', 'else', 'import', 'pass', 'None', 'break', 'except', 'in', 'raise',
    'True', 'class', 'finally', 'is', 'return', 'and', 'continue', 'for', 'lambda', 'try',
    'as', 'def', 'from', 'nonlocal', 'while', 'assert', 'del', 'global', 'not', 'with', 'async', 'elif',

    // Python Built-in Functions
    'abs', 'all', 'any', 'ascii', 'bin', 'bytearray', 'callable', 'chr', 'classmethod', 
    'compile', 'complex', 'delattr', 'dict', 'dir', 'divmod', 'enumerate', 'eval', 'exec', 
    'filter', 'float', 'format', 'frozenset', 'getattr', 'globals', 'hasattr', 'hash', 'help', 
    'hex', 'id', 'input', 'int', 'isinstance', 'issubclass', 'iter', 'len', 'list', 'locals', 
    'map', 'max', 'memoryview', 'min', 'next', 'object', 'oct', 'open', 'ord', 'pow', 'print', 
    'property', 'range', 'repr', 'reversed', 'round', 'set', 'setattr', 'slice', 'sorted', 
    'staticmethod', 'str', 'sum', 'super', 'tuple', 'type', 'vars', 'zip', '__import__',

    // Common Python Data Types
    'int', 'float', 'str', 'bool', 'list', 'tuple', 'dict', 'set', 'frozenset', 'complex', 'bytes', 'bytearray', 'NoneType'
];


// Handle keydown for Ctrl + Space (to autocomplete)
document.addEventListener('keydown', function (event) {
    if (event.key === 'Tab') {
        event.preventDefault(); // Prevent the default behavior for Ctrl + Space

        const suggestions = document.querySelectorAll('#autocomplete-suggestions div');

        // If there’s only one suggestion, auto-complete it
        if (suggestions.length > 0) {
            const suggestionText = suggestions[0].textContent;
            const textarea = document.querySelector('textarea');
            const cursorPosition = textarea.selectionStart;  // Get the cursor position
            const textBeforeCursor = textarea.value.slice(0, cursorPosition);  // Text before the cursor
            const textAfterCursor = textarea.value.slice(cursorPosition);  // Text after the cursor
            
            // Find the last word before the cursor
            const lastWordMatch = textBeforeCursor.match(/(\w+)$/);
            if (lastWordMatch) {
                const lastWord = lastWordMatch[0];  // The partial word
                const newText = textBeforeCursor.slice(0, textBeforeCursor.length - lastWord.length) + suggestionText + textAfterCursor;
                
                // Replace the text with the completed suggestion
                textarea.value = newText;
                textarea.setSelectionRange(cursorPosition + suggestionText.length - lastWord.length, cursorPosition + suggestionText.length - lastWord.length); // Place cursor after the inserted text
            }

            clearSuggestions(); // Hide the suggestions after completion
        }
    }
});

// Function to clear the suggestion box (hide it)
function clearSuggestions() {
    const suggestionBox = document.getElementById('autocomplete-suggestions');
    suggestionBox.style.display = 'none';
}

// Display suggestions based on typed query
function showSuggestions(query) {
    const suggestionBox = document.getElementById('autocomplete-suggestions');
    suggestionBox.innerHTML = ''; // Clear previous suggestions

    // If the query is empty, hide the suggestions
    if (query.length === 0) {
        suggestionBox.style.display = 'none';
        return;
    }

    // Filter the suggestions to find matches anywhere in the word, case-insensitive
    const filteredSuggestions = suggestionsList.filter(item => item.toLowerCase().includes(query.toLowerCase()));

    if (filteredSuggestions.length === 0) {
        suggestionBox.style.display = 'none';
    } else {
        suggestionBox.style.display = 'block';
        filteredSuggestions.forEach(suggestion => {
            const div = document.createElement('div');
            div.textContent = suggestion;

            // Add a click event to manually select the suggestion
            div.addEventListener('click', () => {
                const textarea = document.querySelector('textarea');
                const cursorPosition = textarea.selectionStart;  // Get the cursor position
                const textBeforeCursor = textarea.value.slice(0, cursorPosition);  // Text before the cursor
                const lastWordMatch = textBeforeCursor.match(/(\w+)$/);
                if (lastWordMatch) {
                    const lastWord = lastWordMatch[0];  // The partial word
                    const newText = textBeforeCursor.slice(0, textBeforeCursor.length - lastWord.length) + suggestion + textarea.value.slice(cursorPosition);
                    textarea.value = newText;
                    textarea.setSelectionRange(cursorPosition + suggestion.length - lastWord.length, cursorPosition + suggestion.length - lastWord.length); // Place cursor after the inserted text
                }
                clearSuggestions(); // Hide suggestions after click
            });

            suggestionBox.appendChild(div);
        });
    }
}

// Hide suggestions when Escape key is pressed
document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
        clearSuggestions();
    }
});

// Listen for user input and trigger suggestions based on the last word typed
document.querySelector('textarea').addEventListener('input', function (event) {
    const query = event.target.value.replace(/[()\[\]{}.,]/g, ' ').trim().split(/\s+/).pop(); // Get the last word typed
    showSuggestions(query); // Show suggestions based on the last word typed
});
