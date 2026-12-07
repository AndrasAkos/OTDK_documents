//---------------------------------grid generation-----------------------------------------------
const rows = 3;
const columns = 9;
const gapSize = 5;
const cellSize = screen.width/columns-gapSize-20/columns; // Size for each cell (100px)
let tempElement;
const elementcontainer = document.getElementById('element-container');
elementcontainer.style.gridTemplateColumns = `repeat(${columns}, ${cellSize}px)`; // Use backticks
elementcontainer.style.gridTemplateRows = `repeat(${rows}, ${cellSize}px)`;       // Use backticks

let occupiedCells = Array(rows).fill(null).map(() => Array(columns).fill(null));
let lastClickedPotentiometer = null;
// Generate grid dynamically
for (let row = 0; row < rows; row++) {
    for (let col = 0; col < columns; col++) {
        const cell = document.createElement('div');
        cell.classList.add('grid-cell');
        elementcontainer.appendChild(cell);
    }
}

//-----------------------------------------------------edit---------------------------------------
document.getElementById('edit').addEventListener('click', function() {
    const selectedInterface = document.getElementById('name-select').value;
    window.location.href = `Page1editor?interface=${encodeURIComponent(selectedInterface)}`;
});

let c = 0
//------------------------------Updater-----------------------------------------------------------
var call = window.setInterval(function(){

    let blocksl = document.querySelectorAll('.block.led');
    blocksl.forEach(block => {
        socket.emit('req',{key: block.getAttribute("variable")},(response) => {
            block.style.display = "flex"
            block.children[0].children[0].style.display = "block";
            block.children[0].children[0].style.backgroundColor = interpolate("#808080", "#FFFFFF", response);
            block.children[0].children[0].style.border.color = interpolate("#808080", "#FFFFFF", response);
        })
    });

    let blocksv = document.querySelectorAll('.block.value');
    blocksv.forEach(block => {
        socket.emit('req',{key: block.getAttribute("variable")},(response) => {
            block.style.display = "flex"
            block.children[0].innerHTML = response
            adjustFontSize(block.children[0])

        })
    });

    c++
    let blockimg = document.querySelectorAll('.block.graph');
blockimg.forEach((block, index) => {
    let values = [];
    let labels = [];

    socket.emit('req', { key: block.getAttribute("variable") }, (response) => {
        block.style.display = "flex";
        if (response != null) {
            // Store the response value in the array for this block
            values.push(parseFloat(response));
            labels.push(` ${c}`);  // Or use custom labels if necessary
            
            // Update the chart for this block with the current labels and values
            updateChart(labels, values, index);  // Pass the block's index to associate each chart correctly
        }
    });
});


let blocksp = document.querySelectorAll('.block.potentiometer');
blocksp.forEach(block => {
    socket.emit('req',{key: block.getAttribute("variable")},(response) => {
        Potecio = block.children[1].children[0]
        Potecio.parentElement.children[1].textContent = `${block.getAttribute("variable")}: ${response}`;
        let minValue = parseFloat(Potecio.parentElement.getAttribute("minvalue"));
        let maxValue = parseFloat(Potecio.parentElement.getAttribute("maxvalue"));
        response = Math.max(minValue, Math.min(maxValue, response)); // Limit the response to min and max values
        if (isDragging == false) 
            {
                updateAngle(mapNumberToAngle(response, minValue, maxValue, 0, 360), Potecio);
                const dataToSend = {};
                const variable = block.getAttribute('variable');
                dataToSend[variable] = response;
                block.children[1].children[1].textContent = `${variable}: ${response}`;
                socket.emit('setval', dataToSend);
            }
    })
});
    
    

        

  }, 150);


  function adjustFontSize(element) {
    let fontSize = 60; // Start with a large font size
    element.style.fontSize = fontSize + "px";
  
    while (
      (element.scrollWidth > element.clientWidth || 
       element.scrollHeight > element.clientHeight) && fontSize > 10
    ) {
      fontSize--; // Decrease font size
      element.style.fontSize = fontSize + "px";
    }
  }
  

  
var call2 = window.setInterval(function(){
    
let blockimg = document.querySelectorAll('.block.imagebox');
blockimg.forEach(block => {
    socket.emit('reqimg', {key: block.getAttribute("variable")}, (response) => {
        if (response && response != "0") {
            let img_url = "data:image/jpeg;base64," + response; // Base64 data
            block.children[0].src = img_url;
        }
    });
});


  }, 800);


//------------------led-----------------------------------------------------------------
function interpolate(color1, color2, percent) {
    if(percent>1){
        percent = 1;
    }
    // Convert the hex colors to RGB values
    const r1 = parseInt(color1.substring(1, 3), 16);
    const g1 = parseInt(color1.substring(3, 5), 16);
    const b1 = parseInt(color1.substring(5, 7), 16);
  
    const r2 = parseInt(color2.substring(1, 3), 16);
    const g2 = parseInt(color2.substring(3, 5), 16);
    const b2 = parseInt(color2.substring(5, 7), 16);
  
    // Interpolate the RGB values
    const r = Math.round(r1 + (r2 - r1) * percent);
    const g = Math.round(g1 + (g2 - g1) * percent);
    const b = Math.round(b1 + (b2 - b1) * percent);
  
    // Convert the interpolated RGB values back to a hex color
    return "#" + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  }

//-----------------------------------potentiometer------------------------------------------------------------
let isDragging = false;
let currentAngle = 0;

// Function to get the angle
function getAngle(event, element) {
  const rect = element.getBoundingClientRect();
  const centerX = rect.left + rect.width / 2;
  const centerY = rect.top + rect.height / 2;
  const dx = event.clientX - centerX;
  const dy = event.clientY - centerY;
  return Math.atan2(dy, dx) * (180 / Math.PI);
}

// Function to update the value
function updateValue(angle) {
    if(lastClickedPotentiometer){
        const normalizedAngle = (angle + 360+90) % 360;
        const minValue = parseFloat(lastClickedPotentiometer.parentElement.getAttribute("minvalue"));
        const maxValue = parseFloat(lastClickedPotentiometer.parentElement.getAttribute("maxvalue"));
        const value = Math.round(mapNumberToAngle(((normalizedAngle) / 360) * 100, 0, 100, minValue, maxValue));
        const variable = lastClickedPotentiometer.parentElement.parentElement.getAttribute('variable'); // Get the variable from the last clicked potentiometer
        // Send the value to the server
        const dataToSend = {};
        dataToSend[variable] = value;
        lastClickedPotentiometer.parentElement.children[1].textContent = `${variable}: ${value}`;
        socket.emit('setval', dataToSend);
    }
}
function updateAngle(angle,Potecio){
    const pointer = Potecio.querySelector('.pointer');
    pointer.style.transform = `rotate(${angle}deg)`;
}

// Function to map values
function mapValue(value, sourceMin = 1, sourceMax = 100, targetMin = 10, targetMax = 30) {
  return targetMin + ((value - sourceMin) / (sourceMax - sourceMin)) * (targetMax - targetMin);
}
function mapNumberToAngle(value, valueMin, valueMax, angleMin, angleMax) {
    // Handle invalid input range
    if (valueMin === valueMax) return angleMin;
    
    // Clamp the value to the input range
    if (value < valueMin) value = valueMin;
    if (value > valueMax) value = valueMax;

    // Map value to angle range
    return angleMin + ((value - valueMin) / (valueMax - valueMin)) * (angleMax - angleMin);
}

// Potentiometer event listeners
document.querySelectorAll('.dial').forEach(dial => {
  dial.addEventListener('mousedown', (event) => {
    lastClickedPotentiometer = dial; // Store the last clicked potentiometer
    isDragging = true;
    currentAngle = getAngle(event, dial);
    event.preventDefault(); // Prevent text selection or unwanted behaviors
  });
});

document.addEventListener('mousemove', (event) => {
  if (!isDragging || !lastClickedPotentiometer) return;

  const newAngle = getAngle(event, lastClickedPotentiometer);
  const deltaAngle = newAngle - currentAngle;
  // Adjust the pointer rotation
  currentAngle = newAngle;
  const pointer = lastClickedPotentiometer.querySelector('.pointer');
  const currentRotation = parseFloat(pointer.style.transform.replace(/rotate\((-?\d+(?:\.\d+)?)deg\)/, '$1')) || 0;
  const updatedRotation = currentRotation + deltaAngle;
  pointer.style.transform = `rotate(${updatedRotation}deg)`;
  updateValue(currentAngle);
});


document.addEventListener('mouseup', () => {
  if (isDragging && lastClickedPotentiometer) {
    // Send the value when the mouse is released
    updateValue(currentAngle);
    isDragging = false;
    lastClickedPotentiometer = null; // Reset after sending the value
  }
});




let chartInstances = [];  // Store multiple chart instances in an array
const maxDataPoints = 50;  // Set the maximum number of data points to keep

function updateChart(labels, values, chartIndex) {
    // Get the canvas context directly from the chart container
    const ctx = document.querySelectorAll('.block.graph')[chartIndex].children[0].getContext('2d');

    // Check if the chart instance for this block exists
    if (chartInstances[chartIndex]) {
        // If there are already maxDataPoints, overwrite the oldest data
        if (chartInstances[chartIndex].data.labels.length >= maxDataPoints) {
            // Remove the first (oldest) label and data point
            chartInstances[chartIndex].data.labels.shift();
            chartInstances[chartIndex].data.datasets[0].data.shift();
        }

        // Add the new label and value to the chart (push it to the end)
        chartInstances[chartIndex].data.labels.push(labels[labels.length - 1]);  // Add the latest label
        chartInstances[chartIndex].data.datasets[0].data.push(values[values.length - 1]);  // Add the latest value

        // Update the chart to reflect the new data without animation
        chartInstances[chartIndex].update({
            duration: 0  // Disable animation by setting duration to 0
        });
    } else {
        chartInstances[chartIndex] = new Chart(ctx, {
            type: 'line',  // You can change the chart type (line, bar, etc.)
            data: {
                labels: labels,
                datasets: [{
                    label: 'Value',
                    data: values,
                    borderColor: '#09633C',  // Line color (greenish)
                    backgroundColor: 'rgba(255, 255, 255, 0.37)',  // Background color under the line (light greenish)
                    fill: false,
                    borderWidth: 3,  // Increased line thickness
                    pointRadius: 0,  // Smaller points
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false,  // Remove the legend if you do not want to show it
                        labels: {
                            font: {
                                size: 18,  // Increase legend font size
                                weight: 'bold'  // Make legend text bold
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,  // Let the chart dynamically adjust Y-axis
                        title: {
                            display: true,
                            text: 'Value',
                            color: 'white',  // Y-axis label color (white)
                            font: {
                                size: 18,  // Change the font size of the Y-axis label
                                weight: 'bold'  // Make the label bold
                            }
                        },
                        ticks: {
                            color: 'white',  // Y-axis tick color (white)
                            font: {
                                weight: 'bold',  // Bold Y-axis ticks
                                size: 12  // Increase Y-axis tick font size
                            }
                        },
                        grid: {
                            color: 'white'  // Y-axis grid color (white)
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Time',
                            color: 'white',  // X-axis label color (white)
                            font: {
                                size: 18,  // Change the font size of the X-axis label
                                weight: 'bold'  // Make the label bold
                            }
                        },
                        ticks: {
                            color: 'white',  // X-axis tick color (white)
                            font: {
                                weight: 'bold',  // Bold X-axis ticks
                                size: 12  // Increase X-axis tick font size
                            }
                        },
                        grid: {
                            color: 'white'  // X-axis grid color (white)
                        }
                    }
                },
                animation: {
                    duration: 0  // Disable animation by setting duration to 0
                },
                layout: {
                    padding: {
                        top: 0,  // No padding on top
                        left: 0, // No padding on left
                        right: 0, // No padding on right
                        bottom: 0  // No padding on bottom
                    }
                }
            }
        });
    }
}


document.getElementById("name-select").addEventListener("change", function() {
    const selectedInterface = this.value;
    window.location.href = `/Page1?interface=${encodeURIComponent(selectedInterface)}`;
});

document.querySelectorAll('.ElementButton').forEach(button => {
    button.addEventListener('click', function() {
        const parentElement = button.parentElement;
        const firstChild = parentElement.children[0];
        const buttonTaskSelection = firstChild.getAttribute('ButtonTaskSelection');
        const buttonProgramSelection = firstChild.getAttribute('ButtonProgramSelection');
        const buttonCommandLine = firstChild.getAttribute('ButtonCommandLine');
        console.log("buttonpressed",buttonTaskSelection)
        if (buttonTaskSelection === 'Code') {
            // Do something for code
            console.log('Code task selected:', buttonCommandLine);
            socket.emit('run_code', { code: buttonCommandLine });
            
        } else if (buttonTaskSelection === 'Program') {
            // Do something for Program
            console.log('Program task selected:', buttonProgramSelection);
            socket.emit('run_file', { filename: buttonProgramSelection });
            
        }
    });
});


document.getElementById('new').addEventListener('click', function() {
    let name = prompt("Please enter the file name:", "New Interface");
    if (name == null || name == "") {
      console.log("User cancelled.");
    } else {
      if (!name.endsWith(".json")) {
        name += ".json";
      }
      window.location.href = `Page1editor?interface=${encodeURIComponent(name)}`;
    }
  });
  