document.addEventListener('DOMContentLoaded', function () {
    // 1. Dynamic ETA Simulation
    const etaElements = document.querySelectorAll('.eta-value');

    function updateETAs() {
        etaElements.forEach(el => {
            const container = el.closest('[data-progress]');
            if (!container) return;

            let currentProgress = parseInt(container.getAttribute('data-progress')) || 0;

            // Calculate random minutes based on progress (0% -> 20 mins, 100% -> 1 min)
            let baseMins = Math.max(1, Math.round(20 * (1 - currentProgress / 100)));

            // Add slight randomness (-1 to +1)
            let randomVariation = Math.floor(Math.random() * 3) - 1;
            let finalMins = Math.max(1, baseMins + randomVariation);

            el.textContent = finalMins;

            // If arrived, we don't update
            if (currentProgress >= 100) {
                el.parentElement.innerHTML = '<span class="text-success">Arrived</span>';
            }
        });
    }

    // Initial update
    updateETAs();

    // Update every 30 seconds
    setInterval(updateETAs, 30000);

    // 2. Simulated Bus Movement Animation
    function simulateMovement() {
        const busIcons = document.querySelectorAll('.tracking-bus');

        busIcons.forEach(bus => {
            const currentLeft = parseFloat(bus.style.left) || 0;
            if (currentLeft < 100) {
                // Move bus by 0.5% - 1.5% every few seconds
                let increment = (Math.random() * 1) + 0.5;
                let newLeft = Math.min(100, currentLeft + increment);
                bus.style.left = newLeft + '%';

                // Update progress attribute on the ETA parent
                const busId = bus.id.split('-')[1];
                const etaParent = document.querySelector(`[data-bus-id="${busId}"]`);
                if (etaParent) {
                    etaParent.setAttribute('data-progress', Math.round(newLeft));
                    updateETAs(); // Update ETA display immediately
                }
            }
        });
    }

    // Simulate movement every 5 seconds
    setInterval(simulateMovement, 5000);

    // 3. Simple Search/Filter for tracking cards (Optional extra)
    const searchInput = document.createElement('div');
    // We could add a search bar implementation here if needed
});

// Helper for ticker animation pause on hover
const ticker = document.querySelector('.ticker');
if (ticker) {
    ticker.addEventListener('mouseenter', () => ticker.style.animationPlayState = 'paused');
    ticker.addEventListener('mouseleave', () => ticker.style.animationPlayState = 'running');
}
