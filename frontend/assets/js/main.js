const API_BASE = 'http://localhost:5000/api';

// Navigation Logic
document.addEventListener('DOMContentLoaded', () => {
    const navLinks = document.querySelectorAll('.nav-links li');
    const panels = document.querySelectorAll('.panel');
    const titleEl = document.getElementById('current-panel-title');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            // Remove active from all
            navLinks.forEach(l => l.classList.remove('active'));
            panels.forEach(p => p.classList.remove('active'));

            // Add active to clicked
            link.classList.add('active');
            
            // Show corresponding panel
            const targetId = link.getAttribute('data-target');
            document.getElementById(`panel-${targetId}`).classList.add('active');
            
            // Update Title
            titleEl.textContent = link.textContent.trim();
        });
    });

    // Report Generation
    document.getElementById('btn-export-report').addEventListener('click', () => {
        window.location.href = `${API_BASE}/export/pdf`;
    });
});

// Utility Functions
const API = {
    async get(endpoint) {
        try {
            const res = await fetch(`${API_BASE}${endpoint}`);
            if (!res.ok) throw new Error('API Error');
            return await res.json();
        } catch (err) {
            console.error(err);
            return null;
        }
    },
    async post(endpoint, data) {
        try {
            const res = await fetch(`${API_BASE}${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            return await res.json();
        } catch (err) {
            console.error(err);
            return { error: true, message: err.message };
        }
    }
};

function formatBytes(bytes, decimals = 2) {
    if (!+bytes) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
}
