function toggleDetails(vehicleId) {
    console.log("Toggle called for vehicle:", vehicleId);
    const details = document.getElementById(`details-${vehicleId}`);
    const toggleIcon = document.getElementById(`toggle-icon-${vehicleId}`);

    if (details.style.display === "none" || details.style.display === "") {
        details.style.display = "block";
        toggleIcon.classList.remove("fa-chevron-down");
        toggleIcon.classList.add("fa-chevron-up");
        toggleIcon.classList.add("active");
    } else {
        details.style.display = "none";
        toggleIcon.classList.remove("fa-chevron-up");
        toggleIcon.classList.add("fa-chevron-down");
        toggleIcon.classList.remove("active");
    }
}

// Alternative approach using event listeners
document.addEventListener('DOMContentLoaded', function() {
    const vehicleItems = document.querySelectorAll('.vehicle-item');
    vehicleItems.forEach(item => {
        item.addEventListener('click', function() {
            // Extract vehicle ID from the vehicle-id span
            const vehicleIdText = this.querySelector('.vehicle-id').textContent;
            const vehicleId = vehicleIdText.split(' ')[1];
            toggleDetails(vehicleId);
        });
    });
});