// SeedPulse Central Management Dashboard Controller

let regionChartInstance = null;
let varietyChartInstance = null;
let topicChartInstance = null;

// Expose refresh function to sandbox.js
window.refreshDashboard = async function() {
    try {
        const res = await fetch('/api/admin/metrics');
        const data = await res.json();
        if (data.success) {
            updateMetrics(data.metrics);
            updateCharts(data.metrics);
            updateTables(data.metrics);
        }
    } catch (err) {
        console.error("Dashboard update failed:", err);
    }
};

function updateMetrics(metrics) {
    document.getElementById('stat-total-farmers').textContent = metrics.total_farmers;
    document.getElementById('stat-pending-orders').textContent = metrics.pending_orders;
    document.getElementById('stat-pending-callbacks').textContent = metrics.pending_callbacks;
    document.getElementById('stat-total-queries').textContent = metrics.total_queries;
}

function updateCharts(metrics) {
    // 1. Regional Distribution
    const regionLabels = Object.keys(metrics.regions);
    const regionValues = Object.values(metrics.regions);
    
    if (regionChartInstance) {
        regionChartInstance.data.labels = regionLabels;
        regionChartInstance.data.datasets[0].data = regionValues;
        regionChartInstance.update();
    } else {
        const ctx = document.getElementById('regionChart').getContext('2d');
        regionChartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: regionLabels,
                datasets: [{
                    label: 'Farmers',
                    data: regionValues,
                    backgroundColor: 'rgba(6, 182, 212, 0.6)',
                    borderColor: '#06b6d4',
                    borderWidth: 1.5,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { color: '#94a3b8', stepSize: 1 },
                        grid: { color: 'rgba(255,255,255,0.05)' }
                    },
                    x: { ticks: { color: '#94a3b8' }, grid: { display: false } }
                }
            }
        });
    }

    // 2. Seed Popularity
    const varietyLabels = Object.keys(metrics.variety_popularity);
    const varietyValues = Object.values(metrics.variety_popularity);
    
    if (varietyChartInstance) {
        varietyChartInstance.data.labels = varietyLabels;
        varietyChartInstance.data.datasets[0].data = varietyValues;
        varietyChartInstance.update();
    } else {
        const ctx = document.getElementById('varietyChart').getContext('2d');
        varietyChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: varietyLabels,
                datasets: [{
                    data: varietyValues,
                    backgroundColor: ['#10b981', '#f59e0b', '#8b5cf6', '#06b6d4', '#ec4899'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: '#94a3b8', boxWidth: 10, font: { size: 9 } }
                    }
                }
            }
        });
    }

    // 3. AI Topic Breakdown
    const topicLabels = Object.keys(metrics.queries_by_topic);
    const topicValues = Object.values(metrics.queries_by_topic);
    
    if (topicChartInstance) {
        topicChartInstance.data.labels = topicLabels;
        topicChartInstance.data.datasets[0].data = topicValues;
        topicChartInstance.update();
    } else {
        const ctx = document.getElementById('topicChart').getContext('2d');
        topicChartInstance = new Chart(ctx, {
            type: 'polarArea',
            data: {
                labels: topicLabels,
                datasets: [{
                    data: topicValues,
                    backgroundColor: [
                        'rgba(139, 92, 246, 0.5)',
                        'rgba(16, 185, 129, 0.5)',
                        'rgba(245, 158, 11, 0.5)',
                        'rgba(6, 182, 212, 0.5)',
                        'rgba(239, 68, 68, 0.5)'
                    ],
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: '#94a3b8', boxWidth: 10, font: { size: 9 } }
                    }
                },
                scales: {
                    r: {
                        ticks: { display: false },
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        angleLines: { color: 'rgba(255,255,255,0.05)' }
                    }
                }
            }
        });
    }
}

function updateTables(metrics) {
    // 1. Callbacks Queue Table
    const callbacksBody = document.querySelector('#callbacks-table tbody');
    callbacksBody.innerHTML = '';
    
    const pendingCallbacks = metrics.recent_callbacks.filter(c => c.status === 'Pending');
    if (pendingCallbacks.length === 0) {
        callbacksBody.innerHTML = '<tr><td colspan="5" class="text-center">No callback requests pending.</td></tr>';
    } else {
        pendingCallbacks.forEach(c => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${c.farmer_phone}</strong></td>
                <td><span class="status-pill pending">${c.category}</span></td>
                <td>${c.details || ''}</td>
                <td><small>${c.created_at}</small></td>
                <td>
                    <button class="btn-resolve" onclick="resolveCallback(${c.id})"><i class="fa-solid fa-check"></i> Mark Resolved</button>
                </td>
            `;
            callbacksBody.appendChild(tr);
        });
    }

    // 2. Pending Orders Table
    const ordersBody = document.querySelector('#orders-table tbody');
    ordersBody.innerHTML = '';
    
    const pendingOrders = metrics.recent_orders.filter(o => o.status === 'Pending' || o.status === 'Approved');
    if (pendingOrders.length === 0) {
        ordersBody.innerHTML = '<tr><td colspan="6" class="text-center">No active or pending orders.</td></tr>';
    } else {
        pendingOrders.forEach(o => {
            const tr = document.createElement('tr');
            let actionButtons = '';
            if (o.status === 'Pending') {
                actionButtons = `<button class="btn-approve" onclick="updateOrderStatus(${o.id}, 'Approved')">Approve</button>`;
            } else if (o.status === 'Approved') {
                actionButtons = `<button class="btn-complete" onclick="updateOrderStatus(${o.id}, 'Completed')">Complete</button>`;
            }
            
            let statusClass = o.status.toLowerCase();
            tr.innerHTML = `
                <td><strong>${o.farmer_phone}</strong></td>
                <td>${o.variety_name}</td>
                <td>${o.quantity}</td>
                <td>${o.depot_name}</td>
                <td><small>${o.created_at}</small></td>
                <td>
                    <span class="status-pill ${statusClass}" style="margin-right: 5px;">${o.status}</span>
                    ${actionButtons}
                </td>
            `;
            ordersBody.appendChild(tr);
        });
    }

    // 3. Registered Farmers Table
    const farmersBody = document.querySelector('#farmers-table tbody');
    farmersBody.innerHTML = '';
    if (metrics.recent_farmers.length === 0) {
        farmersBody.innerHTML = '<tr><td colspan="6" class="text-center">No registered farmers.</td></tr>';
    } else {
        metrics.recent_farmers.forEach(f => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${f.phone}</strong></td>
                <td>${f.name}</td>
                <td>${f.location}</td>
                <td><span class="table-badge highlight">${f.seed_variety || 'Browsing'}</span></td>
                <td><small>${f.language}</small></td>
                <td><small>${f.registered_at}</small></td>
            `;
            farmersBody.appendChild(tr);
        });
    }
}

// Global action helpers
window.updateOrderStatus = async function(orderId, status) {
    try {
        const res = await fetch('/api/admin/order-update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ order_id: orderId, status: status })
        });
        const data = await res.json();
        if (data.success) {
            window.refreshDashboard();
        }
    } catch (err) {
        console.error("Order status update failed:", err);
    }
};

window.resolveCallback = async function(callbackId) {
    try {
        const res = await fetch('/api/admin/callback-resolve', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ callback_id: callbackId, status: 'Resolved' })
        });
        const data = await res.json();
        if (data.success) {
            window.refreshDashboard();
        }
    } catch (err) {
        console.error("Resolving callback failed:", err);
    }
};

// Start poller loop
window.refreshDashboard();
setInterval(window.refreshDashboard, 8000);
