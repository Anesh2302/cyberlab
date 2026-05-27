document.addEventListener('DOMContentLoaded', () => {
    const btnTest = document.getElementById('btn-test-xss');
    const payloadSelect = document.getElementById('xss-payload-select');
    const payloadInput = document.getElementById('xss-payload');

    payloadSelect.addEventListener('change', (e) => {
        if (e.target.value) {
            payloadInput.value = e.target.value;
        }
    });

    btnTest.addEventListener('click', async () => {
        const url = document.getElementById('xss-target').value;
        const payload = payloadInput.value;
        const waf_level = document.getElementById('xss-waf').value;

        if(!url || !payload) return alert('URL and Payload required');

        btnTest.disabled = true;
        btnTest.innerHTML = '<i class="ph ph-spinner ph-spin"></i> Injecting...';

        document.getElementById('xss-empty').style.display = 'none';
        document.getElementById('xss-result-area').style.display = 'none';

        const data = await API.post('/xss-test', { url, payload, waf_level });

        btnTest.disabled = false;
        btnTest.innerHTML = '<i class="ph ph-shield-chevron"></i> Inject Payload';

        if(data && !data.error) {
            displayXssResults(data);
        }
    });
});

function displayXssResults(data) {
    document.getElementById('xss-result-area').style.display = 'block';
    
    const title = document.getElementById('xss-status-title');
    const badge = document.getElementById('xss-severity-badge');
    
    if (data.vulnerable) {
        title.textContent = 'VULNERABLE - REFLECTION DETECTED';
        title.className = 'text-danger';
        badge.textContent = data.severity;
        badge.className = `badge badge-${data.severity.toLowerCase()}`;
    } else {
        title.textContent = 'SAFE - PAYLOAD SANITIZED OR BLOCKED';
        title.className = 'text-accent';
        badge.textContent = data.waf_detected ? 'WAF BLOCKED' : 'SANITIZED';
        badge.className = 'badge badge-info';
    }

    let ctxHtml = `<strong>Injection Context:</strong> ${data.context}`;
    if (data.waf_detected) {
        ctxHtml += `<br><span class="text-warning mt-1" style="display:inline-block"><i class="ph ph-shield"></i> ${data.waf_message}</span>`;
    }
    
    document.getElementById('xss-context').innerHTML = ctxHtml;
    
    // Highlight the payload in the reflection if vulnerable
    let snippet = data.response_snippet;
    if (data.vulnerable && data.reflected) {
        // Simple highlight by escaping the payload and wrapping it
        // In real world, this is complex, but for simulation we just escape snippet normally
        // Actually the backend returns it safely, we just put it in <pre>
        document.getElementById('xss-reflection').textContent = snippet;
        document.getElementById('xss-reflection').style.borderColor = 'var(--danger)';
    } else {
        document.getElementById('xss-reflection').textContent = snippet;
        document.getElementById('xss-reflection').style.borderColor = 'var(--border)';
    }
}
