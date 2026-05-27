document.addEventListener('DOMContentLoaded', () => {
    const termInput = document.getElementById('term-input');
    const termOutput = document.getElementById('term-output');
    const termWindow = document.getElementById('terminal-window');

    let history = [];
    let historyIndex = -1;

    // Focus input when clicking anywhere in terminal
    termWindow.addEventListener('click', () => {
        termInput.focus();
    });

    termInput.addEventListener('keydown', async (e) => {
        if (e.key === 'Enter') {
            const cmd = termInput.value.trim();
            termInput.value = '';
            
            if (!cmd) return;

            // Add to history
            history.push(cmd);
            historyIndex = history.length;

            // Echo command
            appendLine(`operator@cyberlab:~$ ${cmd}`, 'var(--text-main)');

            if (cmd.toLowerCase() === 'clear') {
                termOutput.innerHTML = '';
                return;
            }

            // Lock input
            termInput.disabled = true;

            // Fake latency
            await new Promise(r => setTimeout(r, 200 + Math.random() * 300));

            // Execute
            const res = await API.post('/terminal', { command: cmd });
            
            if (res && res.output) {
                if (res.output === '__CLEAR__') {
                    termOutput.innerHTML = '';
                } else {
                    const color = res.error ? 'var(--danger)' : '#00ff00';
                    // Split output by newlines and append line by line
                    const lines = res.output.split('\n');
                    for (let line of lines) {
                        appendLine(line, color);
                        await new Promise(r => setTimeout(r, 10)); // tiny delay for typewriter effect
                    }
                }
            } else {
                appendLine('Connection to terminal daemon lost.', 'var(--danger)');
            }

            termInput.disabled = false;
            termInput.focus();
            scrollToBottom();
        } 
        // History navigation
        else if (e.key === 'ArrowUp') {
            e.preventDefault();
            if (historyIndex > 0) {
                historyIndex--;
                termInput.value = history[historyIndex];
            }
        } 
        else if (e.key === 'ArrowDown') {
            e.preventDefault();
            if (historyIndex < history.length - 1) {
                historyIndex++;
                termInput.value = history[historyIndex];
            } else {
                historyIndex = history.length;
                termInput.value = '';
            }
        }
    });

    function appendLine(text, color = '#00ff00') {
        const div = document.createElement('div');
        div.className = 'term-line';
        div.style.color = color;
        div.textContent = text || '\u00A0'; // Use non-breaking space for empty lines to preserve height
        termOutput.appendChild(div);
        scrollToBottom();
    }

    function scrollToBottom() {
        termWindow.scrollTop = termWindow.scrollHeight;
    }
});
