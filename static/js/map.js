const DEFAULT_LAT = 18.4695;
const DEFAULT_LNG = 73.8890;

const PRIORITY_COLORS = {
    "Critical": "#dc2626",
    "High": "#ea580c",
    "Medium": "#eab308",
    "Low": "#16a34a"
};

const CATEGORY_ICONS = {
    "Fire": "🔥",
    "Medical": "🚑",
    "Flood": "🌊",
    "Accident": "🚗",
    "Safety": "🚨",
    "Infrastructure": "⚡"
};

function initLocationPicker(mapId, latInputId, lngInputId, statusId) {
    const mapEl = document.getElementById(mapId);
    if (!mapEl) return;

    const map = L.map(mapId).setView([DEFAULT_LAT, DEFAULT_LNG], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap'
    }).addTo(map);

    let marker = L.marker([DEFAULT_LAT, DEFAULT_LNG], { draggable: true }).addTo(map);

    function updateCoords(lat, lng, message) {
        document.getElementById(latInputId).value = lat.toFixed(6);
        document.getElementById(lngInputId).value = lng.toFixed(6);
        marker.setLatLng([lat, lng]);
        if (statusId && message) {
            document.getElementById(statusId).textContent = message;
        }
    }

    map.on("click", function (e) {
        updateCoords(e.latlng.lat, e.latlng.lng, "Location selected on map.");
    });

    marker.on("dragend", function () {
        const pos = marker.getLatLng();
        updateCoords(pos.lat, pos.lng, "Pin adjusted on map.");
    });

    window.detectCurrentLocation = function () {
        const statusEl = document.getElementById(statusId);
        if (!navigator.geolocation) {
            statusEl.textContent = "Geolocation not supported. Click on the map instead.";
            return;
        }
        statusEl.textContent = "Detecting your location...";
        navigator.geolocation.getCurrentPosition(
            function (position) {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                map.setView([lat, lng], 16);
                updateCoords(lat, lng, "Current GPS location captured!");
            },
            function (error) {
                if (error.code === error.PERMISSION_DENIED) {
                    statusEl.textContent = "Location permission denied. Click directly on the map.";
                } else {
                    statusEl.textContent = "Unable to detect GPS. Click on the map to pick location.";
                }
            },
            { enableHighAccuracy: true, timeout: 8000 }
        );
    };
}

function initIncidentMap(mapId) {
    const mapEl = document.getElementById(mapId);
    if (!mapEl) return;

    const map = L.map(mapId).setView([DEFAULT_LAT, DEFAULT_LNG], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap'
    }).addTo(map);

    const legend = L.control({ position: "bottomright" });
    legend.onAdd = function () {
        const div = L.DomUtil.create("div", "map-legend");
        div.innerHTML = `
            <strong>Priority</strong><br>
            <span class="legend-dot" style="background:#dc2626"></span>Critical<br>
            <span class="legend-dot" style="background:#ea580c"></span>High<br>
            <span class="legend-dot" style="background:#eab308"></span>Medium<br>
            <span class="legend-dot" style="background:#16a34a"></span>Low
        `;
        return div;
    };
    legend.addTo(map);

    fetch("/api/incidents")
        .then(res => res.json())
        .then(incidents => {
            incidents.forEach(item => {
                if (!item.latitude || !item.longitude) return;
                const color = PRIORITY_COLORS[item.priority] || "#2563eb";
                const icon = CATEGORY_ICONS[item.category] || "📍";

                const circle = L.circleMarker([item.latitude, item.longitude], {
                    radius: item.priority === "Critical" ? 12 : 9,
                    fillColor: color,
                    color: "#1e293b",
                    weight: 1.5,
                    opacity: 1,
                    fillOpacity: 0.85
                }).addTo(map);

                circle.bindPopup(`
                    <div style="min-width:180px">
                        <strong>${icon} ${item.category}: ${item.title}</strong><br>
                        <span style="color:${color};font-weight:bold;">Priority: ${item.priority}</span> | 
                        <span>Status: ${item.status}</span><br>
                        <p style="margin:6px 0;font-size:12px;">${item.description}</p>
                        <small style="color:#64748b;">Lat: ${item.latitude}, Lng: ${item.longitude}</small>
                    </div>
                `);
            });
        })
        .catch(err => console.error("Failed to load incidents:", err));
}