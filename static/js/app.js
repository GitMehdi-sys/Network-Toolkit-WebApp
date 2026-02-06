// API Base URL
const API_BASE = '';

// Utility function to show loading state
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    element.className = 'result-box loading';
    element.innerHTML = '<div class="spinner"></div>';
}

// Utility function to show error
function showError(elementId, message) {
    const element = document.getElementById(elementId);
    element.className = 'result-box error';
    element.innerHTML = `<p style="color: #ff6b6b; font-weight: 600;">❌ ${message}</p>`;
}

// Utility function to show success
function showSuccess(elementId, content) {
    const element = document.getElementById(elementId);
    element.className = 'result-box success';
    element.innerHTML = content;
}

// IP Lookup Function
async function lookupIP() {
    const ipInput = document.getElementById('ip-input');
    const ip = ipInput.value.trim();
    const resultBox = 'ip-result';

    if (!ip) {
        showError(resultBox, 'Please enter an IP address');
        return;
    }

    showLoading(resultBox);

    try {
        const response = await fetch(`${API_BASE}/api/ip-lookup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ ip })
        });

        const data = await response.json();

        if (!response.ok) {
            showError(resultBox, data.error || 'Failed to lookup IP');
            return;
        }

        const html = `
            <div class="result-section">
                <h3>IP Information</h3>
                <div class="result-item"><strong>IP Address:</strong> ${data.ip}</div>
                <div class="result-item"><strong>Country:</strong> ${data.country} (${data.countryCode})</div>
                <div class="result-item"><strong>Region:</strong> ${data.region}</div>
                <div class="result-item"><strong>City:</strong> ${data.city}</div>
                <div class="result-item"><strong>ZIP:</strong> ${data.zip || 'N/A'}</div>
                <div class="result-item"><strong>Timezone:</strong> ${data.timezone}</div>
                <div class="result-item"><strong>Coordinates:</strong> ${data.lat}, ${data.lon}</div>
                <div class="result-item"><strong>ISP:</strong> ${data.isp}</div>
                <div class="result-item"><strong>Organization:</strong> ${data.org}</div>
                <div class="result-item"><strong>AS:</strong> ${data.as}</div>
            </div>
        `;

        showSuccess(resultBox, html);

    } catch (error) {
        showError(resultBox, 'Network error: ' + error.message);
    }
}

// DNS Lookup Function
async function lookupDNS() {
    const dnsInput = document.getElementById('dns-input');
    const domain = dnsInput.value.trim();
    const resultBox = 'dns-result';

    if (!domain) {
        showError(resultBox, 'Please enter a domain name');
        return;
    }

    showLoading(resultBox);

    try {
        const response = await fetch(`${API_BASE}/api/dns-lookup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ domain })
        });

        const data = await response.json();

        if (!response.ok) {
            showError(resultBox, data.error || 'Failed to lookup DNS');
            return;
        }

        let html = `<div class="result-section"><h3>DNS Records for ${data.domain}</h3>`;

        // A Records
        html += `<div class="result-item">
            <strong>A Records (IPv4):</strong><br>
            ${data.records.A.length > 0 ? data.records.A.join('<br>') : 'None found'}
        </div>`;

        // AAAA Records
        html += `<div class="result-item">
            <strong>AAAA Records (IPv6):</strong><br>
            ${data.records.AAAA.length > 0 ? data.records.AAAA.join('<br>') : 'None found'}
        </div>`;

        // MX Records
        html += `<div class="result-item">
            <strong>MX Records (Mail):</strong><br>
            ${data.records.MX.length > 0 ? data.records.MX.join('<br>') : 'None found'}
        </div>`;

        // NS Records
        html += `<div class="result-item">
            <strong>NS Records (Nameservers):</strong><br>
            ${data.records.NS.length > 0 ? data.records.NS.join('<br>') : 'None found'}
        </div>`;

        html += '</div>';

        showSuccess(resultBox, html);

    } catch (error) {
        showError(resultBox, 'Network error: ' + error.message);
    }
}

// Ping Function
async function pingHost() {
    const pingInput = document.getElementById('ping-input');
    const host = pingInput.value.trim();
    const resultBox = 'ping-result';

    if (!host) {
        showError(resultBox, 'Please enter a host or IP address');
        return;
    }

    showLoading(resultBox);

    try {
        const response = await fetch(`${API_BASE}/api/ping`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ host })
        });

        const data = await response.json();

        if (!response.ok && data.error) {
            showError(resultBox, data.error);
            return;
        }

        if (!data.success) {
            const html = `
                <div class="result-section">
                    <h3>Ping Failed</h3>
                    <div class="result-item"><strong>Host:</strong> ${data.host}</div>
                    <div class="result-item" style="color: #ff6b6b;"><strong>Status:</strong> Unreachable</div>
                    <div class="result-item"><strong>Error:</strong> ${data.error}</div>
                </div>
            `;
            showError(resultBox, html);
            return;
        }

        const html = `
            <div class="result-section">
                <h3>Ping Results</h3>
                <div class="result-item"><strong>Host:</strong> ${data.host}</div>
                <div class="result-item"><strong>Packets Sent:</strong> ${data.packets_sent}</div>
                <div class="result-item"><strong>Packets Received:</strong> ${data.packets_received}</div>
                <div class="result-item"><strong>Packet Loss:</strong> ${data.packet_loss}</div>
                <div class="result-item"><strong>Average Latency:</strong> ${data.avg_latency || 'N/A'}</div>
                <div class="result-item">
                    <strong>Output:</strong>
                    <div class="ping-output">${data.output}</div>
                </div>
            </div>
        `;

        showSuccess(resultBox, html);

    } catch (error) {
        showError(resultBox, 'Network error: ' + error.message);
    }
}

// Port Check Function
async function checkPort() {
    const hostInput = document.getElementById('port-host-input');
    const portInput = document.getElementById('port-number-input');
    const host = hostInput.value.trim();
    const port = portInput.value.trim();
    const resultBox = 'port-result';

    if (!host || !port) {
        showError(resultBox, 'Please enter both host and port');
        return;
    }

    showLoading(resultBox);

    try {
        const response = await fetch(`${API_BASE}/api/port-check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ host, port })
        });

        const data = await response.json();

        if (!response.ok && data.error) {
            showError(resultBox, data.error);
            return;
        }

        const statusClass = data.status === 'open' ? 'status-open' : 'status-closed';
        const statusIcon = data.status === 'open' ? '✅' : '❌';

        const html = `
            <div class="result-section">
                <h3>Port Check Results</h3>
                <div class="result-item"><strong>Host:</strong> ${data.host}</div>
                <div class="result-item"><strong>Port:</strong> ${data.port}</div>
                <div class="result-item">
                    <strong>Status:</strong> 
                    <span class="${statusClass}">${statusIcon} ${data.status.toUpperCase()}</span>
                </div>
                <div class="result-item"><strong>Message:</strong> ${data.message}</div>
            </div>
        `;

        showSuccess(resultBox, html);

    } catch (error) {
        showError(resultBox, 'Network error: ' + error.message);
    }
}

// Allow Enter key to submit
document.getElementById('ip-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') lookupIP();
});

document.getElementById('dns-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') lookupDNS();
});

document.getElementById('ping-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') pingHost();
});

document.getElementById('port-number-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') checkPort();
});