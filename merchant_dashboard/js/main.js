// js/main.js — THE FULL EMPIRE BRAIN

// ===============================
// CONFIGURATION
// ===============================
const API_BASE = "http://127.0.0.1:8000/api";
const WS_URL = "ws://127.0.0.1:8001/ws/merchant/dashboard/";
let socket = null;
let currentBranch = "Ladipo Main Branch";

// ===============================
// WEBSOCKET REALTIME CONNECTION
// ===============================
function connectWebSocket() {
    socket = new WebSocket(WS_URL);

    socket.onopen = () => {
        console.log("Connected to SpareLink Empire Realtime");
        playBell(); // Notify connection established
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);

        switch (data.type) {
            case "new_order":
                addNewOrder(data.order);
                playBell();
                flashEmergency("NEW ORDER!");
                break;
            case "emergency_call":
                showEmergencyAlert(data);
                playBell();
                break;
            case "rider_location":
                updateRiderOnMap(data.rider_id, data.lat, data.lng);
                break;
            case "order_status":
                updateOrderStatus(data.order_id, data.status);
                break;
            default:
                console.warn("Unknown websocket event:", data.type);
        }
    };

    socket.onclose = () => {
        setTimeout(connectWebSocket, 3000); // Reconnect after 3s if disconnected
    };
}

// ===============================
// UI NOTIFICATIONS
// ===============================
function playBell() {
    const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-bell-notification-933.mp3');
    audio.play();
}

function flashEmergency(message) {
    const alert = document.createElement("div");
    alert.innerHTML = `
        <div style="position:fixed;top:0;left:0;right:0;
                    background:#e63946;color:white;text-align:center;
                    padding:20px;font-size:20px;z-index:9999;
                    animation:blink 1s infinite">
            ${message}
        </div>`;
    document.body.appendChild(alert);
    setTimeout(() => alert.remove(), 5000);
}

// ===============================
// DASHBOARD ORDERS
// ===============================
function addNewOrder(order) {
    const table = document.querySelector(".orders-table");
    const row = document.createElement("tr");
    row.innerHTML = `
        <td>#${order.id}</td>
        <td>${order.customer_name}</td>
        <td>₦${order.total_amount}</td>
        <td>${order.payment_method}</td>
        <td><button onclick="assignRider(${order.id})">Assign Rider</button></td>
    `;
    table.insertBefore(row, table.firstChild.nextSibling);
}

function assignRider(orderId) {
    const riders = ["Chukwudi", "Emeka", "Ahmed", "Tunde"];
    const rider = riders[Math.floor(Math.random() * riders.length)];

    fetch(`${API_BASE}/orders/${orderId}/assign-rider/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rider_name: rider })
    });

    alert(`Order #${orderId} assigned to ${rider}`);
}

// ===============================
// DASHBOARD DATA
// ===============================
async function loadDashboard() {
    try {
        const res = await fetch(`${API_BASE}/merchant/dashboard/`);
        const data = await res.json();

        document.querySelector(".revenue").textContent = `₦${data.today_revenue}`;
        document.querySelectorAll(".stats .card h3")[0].textContent = data.new_orders;
        document.querySelectorAll(".stats .card h3")[1].textContent = `₦${data.cod_collected}`;
        document.querySelectorAll(".stats .card h3")[2].textContent = data.active_riders;
    } catch (err) {
        console.error("Failed to load dashboard data:", err);
    }
}

// ===============================
// SUBSCRIPTION HISTORY
// ===============================
async function loadSubscriptionHistory() {
    try {
        const res = await fetch(`${API_BASE}/merchant/subscription/history/`, {
            headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}` }
        });
        const data = await res.json();

        const tbody = document.getElementById("subscriptionTable");
        tbody.innerHTML = "";

        if (data.history.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center" style="padding:50px;color:#888;">
                        No subscription history yet. Your empire is just beginning.
                    </td>
                </tr>`;
            return;
        }

        // Show current active plan
        const active = data.history.find(s => s.status === "active");
        if (active) {
            document.getElementById("currentPlanCard").classList.remove("hidden");
            document.getElementById("activePlanName").textContent = active.plan_name;
            document.getElementById("activePlanPrice").textContent = `₦${active.amount.toLocaleString()}/${active.billing_cycle}`;
            document.getElementById("nextBillingDate").textContent = new Date(active.next_billing).toLocaleDateString('en-GB', {
                day:'numeric', month:'short', year:'numeric'
            });
        }

        // Fill subscription table
        data.history.forEach(sub => {
            const statusColor = sub.status === "active" ? "#d4edda" : sub.status === "expired" ? "#f8d7da" : "#fff3cd";
            const statusText = sub.status.charAt(0).toUpperCase() + sub.status.slice(1);

            const row = document.createElement("tr");
            row.innerHTML = `
                <td><strong>${sub.plan_name}</strong></td>
                <td>₦${sub.amount.toLocaleString()}</td>
                <td>${sub.billing_cycle}</td>
                <td>
                    <span style="background:${statusColor}; padding:6px 12px; border-radius:50px; font-size:12px; font-weight:bold;">
                        ${statusText}
                    </span>
                </td>
                <td>${new Date(sub.start_date).toLocaleDateString()}</td>
                <td>${sub.next_billing ? new Date(sub.next_billing).toLocaleDateString() : "-"}</td>
                <td>
                    ${sub.status === "active" 
                        ? '<button style="background:#111;color:white;padding:6px 12px;font-size:12px;">Manage</button>' 
                        : '<button style="background:#666;color:white;padding:6px 12px;font-size:12px;" disabled>Ended</button>'
                    }
                </td>
            `;
            tbody.appendChild(row);
        });

    } catch (err) {
        console.error("Failed to load subscription history:", err);
        document.getElementById("subscriptionTable").innerHTML = `
            <tr>
                <td colspan="7" class="text-center" style="padding:40px;color:#c1121f;">
                    Failed to load subscription history
                </td>
            </tr>`;
    }
}

// ===============================
// EVENT LISTENERS
// ===============================
document.querySelector('.tab[data-tab="analytics"]').onclick = function() {
    openTab('analytics');
    loadSubscriptionHistory();  // Load only when user opens Analytics tab
};

// ===============================
// INITIALIZATION
// ===============================
window.onload = () => {
    connectWebSocket();          // Start realtime connection
    loadDashboard();             // Load dashboard data initially
    setInterval(loadDashboard, 30000); // Refresh dashboard every 30 seconds
};