// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Set active navigation link
    setActiveNavLink();
    
    // Add event listeners for vehicle images
    setupImageLightbox();
    
    // Style file input
    styleFileInput();
    
    // Add loading indicators
    setupLoadingIndicators();
    
    // Enhance the directory selection modal
    enhanceDirectorySelection();
    
    // Add entrance animations
    addEntranceAnimations();
    
    // Setup image capture feedback
    setupImageCapture();
    
    // Add vehicle cards hover effect
    setupVehicleCards();
});

// Set active navigation link based on current page
function setActiveNavLink() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('header nav a');
    
    navLinks.forEach(link => {
        const linkPath = link.getAttribute('href');
        if (currentPath === linkPath) {
            link.classList.add('active');
        }
    });
}

// Setup lightbox for vehicle images
function setupImageLightbox() {
    // Create lightbox elements
    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox';
    
    const lightboxImg = document.createElement('img');
    lightbox.appendChild(lightboxImg);
    
    const closeBtn = document.createElement('span');
    closeBtn.className = 'close-lightbox';
    closeBtn.innerHTML = '&times;';
    closeBtn.onclick = () => lightbox.style.display = 'none';
    lightbox.appendChild(closeBtn);
    
    document.body.appendChild(lightbox);
    
    // Add click event to all vehicle images
    document.querySelectorAll('.vehicle-card img, .result img').forEach(img => {
        img.style.cursor = 'pointer';
        img.addEventListener('click', function() {
            lightboxImg.src = this.src;
            lightbox.style.display = 'block';
        });
    });
    
    // Close lightbox when clicking outside the image
    lightbox.addEventListener('click', function(e) {
        if (e.target === lightbox) {
            lightbox.style.display = 'none';
        }
    });
}

// Style file input to match design
function styleFileInput() {
    const fileInputs = document.querySelectorAll('input[type="file"]');
    
    fileInputs.forEach(input => {
        // Create custom styled button
        const customButton = document.createElement('label');
        customButton.innerHTML = '<i class="fa fa-upload"></i> Choose Files';
        customButton.className = 'custom-file-upload';
        customButton.style.display = 'inline-block';
        customButton.style.padding = '12px 20px';
        customButton.style.backgroundColor = 'rgba(255, 215, 0, 0.2)';
        customButton.style.color = '#FFD700';
        customButton.style.borderRadius = '4px';
        customButton.style.cursor = 'pointer';
        customButton.style.marginRight = '10px';
        customButton.style.transition = 'all 0.3s';
        customButton.style.border = '2px solid rgba(255, 215, 0, 0.5)';
        
        // Create selected files text
        const fileLabel = document.createElement('span');
        fileLabel.textContent = 'No files selected';
        fileLabel.className = 'file-label';
        
        // Replace original input with our custom elements
        const parent = input.parentNode;
        parent.appendChild(customButton);
        parent.appendChild(fileLabel);
        
        // Style the original input and link it to our custom button
        input.id = 'file-upload-' + Math.random().toString(36).substring(7);
        customButton.htmlFor = input.id;
        input.style.opacity = 0;
        input.style.position = 'absolute';
        input.style.zIndex = -1;
        
        // Update file label when files are selected
        input.addEventListener('change', function() {
            if (this.files.length > 0) {
                fileLabel.textContent = this.files.length + ' file(s) selected';
                fileLabel.style.color = '#FFD700';
            } else {
                fileLabel.textContent = 'No files selected';
                fileLabel.style.color = 'white';
            }
        });
        
        // Hover effect
        customButton.addEventListener('mouseover', function() {
            this.style.backgroundColor = 'rgba(255, 215, 0, 0.4)';
            this.style.transform = 'translateY(-2px)';
        });
        
        customButton.addEventListener('mouseout', function() {
            this.style.backgroundColor = 'rgba(255, 215, 0, 0.2)';
            this.style.transform = 'translateY(0)';
        });
    });
}

// Add loading indicators
function setupLoadingIndicators() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        // Create loading indicator
        const loading = document.createElement('div');
        loading.className = 'loading';
        loading.innerHTML = '<div class="loader"></div><p>Processing...</p>';
        form.parentNode.insertBefore(loading, form.nextSibling);
        
        // Show loading on form submit
        form.addEventListener('submit', function() {
            loading.style.display = 'block';
            // Hide form or disable submit button
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = 'Processing...';
            }
        });
    });
}

// Enhance directory selection modal
function enhanceDirectorySelection() {
    // Replace the default prompt with a custom modal
    if (document.querySelector('button[onclick="selectDirectory()"]')) {
        // Override the selectDirectory function
        window.selectDirectory = function() {
            showDirectoryModal();
        };
        
        // Create modal
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.id = 'directoryModal';
        
        modal.innerHTML = `
            <div class="modal-content slide-in-up">
                <span class="close">&times;</span>
                <h2>Select Directory</h2>
                <p>Enter the full path to your vehicle images directory:</p>
                <input type="text" id="directoryPath" placeholder="e.g., C:/Users/YourName/Documents">
                <div class="modal-buttons">
                    <button id="cancelDirectory">Cancel</button>
                    <button id="confirmDirectory">Confirm</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        // Setup event listeners
        document.querySelector('#directoryModal .close').addEventListener('click', function() {
            modal.style.display = 'none';
        });
        
        document.getElementById('cancelDirectory').addEventListener('click', function() {
            modal.style.display = 'none';
        });
        
        document.getElementById('confirmDirectory').addEventListener('click', function() {
            const dir = document.getElementById('directoryPath').value;
            if (dir) {
                // Show loading in modal
                this.disabled = true;
                this.innerHTML = 'Processing...';
                document.getElementById('cancelDirectory').disabled = true;
                
                fetch('/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: `directory=${encodeURIComponent(dir)}`
                })
                .then(response => response.json())
                .then(data => {
                    modal.style.display = 'none';
                    // Show success notification
                    showNotification(`Directory set successfully! Vehicle count: ${data.vehicle_count}`, 'success');
                })
                .catch(error => {
                    // Show error notification
                    showNotification('Error setting directory. Please try again.', 'error');
                })
                .finally(() => {
                    // Reset button state
                    this.disabled = false;
                    this.innerHTML = 'Confirm';
                    document.getElementById('cancelDirectory').disabled = false;
                });
            }
        });
        
        // Close when clicking outside
        window.addEventListener('click', function(event) {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    }
}

// Show directory modal
function showDirectoryModal() {
    const modal = document.getElementById('directoryModal');
    if (modal) {
        modal.style.display = 'block';
    }
}

// Add entrance animations
function addEntranceAnimations() {
    // Animate container
    const container = document.querySelector('.container');
    if (container) {
        container.classList.add('fade-in');
    }
    
    // Animate vehicle cards with staggered delay
    const cards = document.querySelectorAll('.vehicle-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.animation = `slideInUp 0.5s ease-out ${0.1 * index}s forwards`;
    });
    
    // Animate result sections
    const results = document.querySelectorAll('.result');
    results.forEach((result, index) => {
        result.style.opacity = '0';
        result.style.animation = `fadeIn 0.5s ease-out ${0.2 * index}s forwards`;
    });
}

// Setup image capture feedback for CCTV page
function setupImageCapture() {
    const captureButton = document.querySelector('button[onclick="captureImage()"]');
    if (captureButton) {
        // Override the captureImage function
        window.captureImage = function() {
            captureButton.innerHTML = 'Capturing...';
            captureButton.disabled = true;
            
            fetch('/capture_frame', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                if (data.captured_image) {
                    const previewImage = document.getElementById('preview-image');
                    previewImage.src = data.captured_image;
                    previewImage.style.display = 'block';
                    
                    // Hide "No image captured yet" message if it exists
                    const noImageMsg = document.querySelector('.preview-section p');
                    if (noImageMsg) {
                        noImageMsg.style.display = 'none';
                    }
                    
                    // Show success notification
                    showNotification('Image captured successfully!', 'success');
                    
                    // Add animation to the preview image
                    previewImage.style.animation = 'fadeIn 0.5s';
                }
            })
            .catch(error => {
                console.error('Error capturing image:', error);
                showNotification('Error capturing image. Please try again.', 'error');
            })
            .finally(() => {
                captureButton.innerHTML = 'Capture Image';
                captureButton.disabled = false;
            });
        };
    }
}

// Setup vehicle cards hover effects
function setupVehicleCards() {
    const cards = document.querySelectorAll('.vehicle-card');
    cards.forEach(card => {
        // Add subtle animation on hover
        card.addEventListener('mouseover', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.boxShadow = '0 10px 20px rgba(0, 0, 0, 0.5)';
        });
        
        card.addEventListener('mouseout', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '0 4px 8px rgba(0, 0, 0, 0.3)';
        });
    });
}

// Show notifications
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Style the notification
    notification.style.position = 'fixed';
    notification.style.bottom = '20px';
    notification.style.right = '20px';
    notification.style.padding = '15px 20px';
    notification.style.borderRadius = '4px';
    notification.style.zIndex = '9999';
    notification.style.animation = 'fadeIn 0.3s ease-out';
    
    // Set color based on type
    if (type === 'success') {
        notification.style.backgroundColor = 'rgba(46, 204, 113, 0.9)';
        notification.style.color = 'white';
        notification.style.borderLeft = '5px solid #27ae60';
    } else if (type === 'error') {
        notification.style.backgroundColor = 'rgba(231, 76, 60, 0.9)';
        notification.style.color = 'white';
        notification.style.borderLeft = '5px solid #c0392b';
    } else {
        notification.style.backgroundColor = 'rgba(52, 152, 219, 0.9)';
        notification.style.color = 'white';
        notification.style.borderLeft = '5px solid #2980b9';
    }
    
    document.body.appendChild(notification);
    
    // Remove after delay
    setTimeout(() => {
        notification.style.animation = 'fadeOut 0.3s ease-in forwards';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Add animation for fadeOut
const styleSheet = document.createElement('style');
styleSheet.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; }
        to { opacity: 0; }
    }
`;
document.head.appendChild(styleSheet);