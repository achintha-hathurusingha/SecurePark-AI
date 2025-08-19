document.addEventListener('DOMContentLoaded', function() {
    // Get the statistics when the page loads
    updateStats();
    
    // Select Directory button
    const selectDirButton = document.querySelector('.btn-primary');
    if (selectDirButton) {
        selectDirButton.addEventListener('click', function() {
            selectDirectory();
        });
    }
    
    // Capture New Vehicle button
    const captureButton = document.querySelector('.btn-secondary');
    if (captureButton) {
        captureButton.addEventListener('click', function() {
            captureVehicle();
        });
    }
});

// Function to select directory

function captureVehicle() {
    fetch('/capture_vehicle', {
        method: 'POST',
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Display the captured vehicle
            displayCapturedVehicle(data);
        } else if (data.status === 'redirect') {
            alert(data.message);
            window.location.href = data.redirect_url;
        } else {
            alert(`Error: ${data.message}`);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error capturing vehicle');
    });
}

// Function to display captured vehicle
function displayCapturedVehicle(data) {
    // Create a div to display the results
    const resultsDiv = document.createElement('div');
    resultsDiv.className = 'results-section';
    
    resultsDiv.innerHTML = `
        <h2>Vehicle Captured</h2>
        <div class="results-grid">
            <div class="result-item">
                <h3>Vehicle Image</h3>
                <img src="${data.image}" alt="Vehicle" class="result-image">
            </div>
            ${data.plate_image ? `
            <div class="result-item">
                <h3>License Plate</h3>
                <img src="${data.plate_image}" alt="License Plate" class="result-image">
            </div>` : ''}
            <div class="result-item">
                <h3>Vehicle Details</h3>
                <ul>
                    <li>Model: ${data.vehicle_data.model || 'Unknown'}</li>
                    <li>Color: ${data.vehicle_data.color || 'Unknown'}</li>
                    <li>Width: ${data.vehicle_data.width || 'Unknown'}</li>
                    <li>License: ${data.plate_data.number || 'Not detected'}</li>
                </ul>
            </div>
        </div>
    `;
    
    // Insert the results into the page
    const container = document.querySelector('.container');
    
    // Remove any existing results
    const existingResults = document.querySelector('.results-section');
    if (existingResults) {
        existingResults.remove();
    }
    
    container.appendChild(resultsDiv);
    
    // Update stats
    updateStats();
}

// Function to update statistics
function updateStats() {
    fetch('/get_stats')
    .then(response => response.json())
    .then(data => {
        const statItems = document.querySelectorAll('.loading');
        if (statItems.length >= 2) {
            statItems[0].textContent = data.vehicle_count;
            statItems[1].textContent = data.plate_count;
        }
    })
    .catch(error => {
        console.error('Error updating stats:', error);
    });
}