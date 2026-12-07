import { authFetch, requireLogin } from "/static/js/auth.js";
import { formatTime } from "/static/js/utils.js";

const heartBeatRate = 2000;
let wakeTimer = 0;
let lampWasOn = false;

const user = await requireLogin();
if (user) {
  start();
}

async function start() {
  const response = await authFetch("/api/device");
  if (response.status === 404) {
    document.getElementById("noDevice").classList.remove("d-none");
    return;
  }
  document.getElementById("dashboard").classList.remove("d-none");
  if (user.child_name) {
    document.getElementById("greeting").textContent = `${user.child_name}'s room`;
  }

  document.getElementById("moonlight").addEventListener("change", (event) => {
    authFetch("/api/device/moonlight", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ on: event.target.checked }),
    });
  });

  pollServer();
}

async function pollServer() {
  try {
    const response = await authFetch("/api/device/live");
    if (response.ok) {
      showData(await response.json());
    }
    if (wakeTimer === 0) {
      await loadWakeEvents();
    }
    wakeTimer = (wakeTimer + 1) % 5;
  } catch (error) {
    console.error("Polling failed:", error);
    updateBadge(document.getElementById("connectionBadge"), "Server offline", "bg-danger");
  } finally {
    setTimeout(pollServer, heartBeatRate);
  }
}

function showData(data) {
  const badge = document.getElementById("connectionBadge");
  updateBadge(badge, data.device_online ? "Device online" : "Device offline",
    data.device_online ? "bg-success" : "bg-danger");

  const nightLightMode = data.mode === "night_light";
  document.getElementById("modeLabel").textContent = nightLightMode ? "Night light mode" : "Motion mode";
  document.getElementById("lightCard").classList.toggle("d-none", !nightLightMode);
  document.getElementById("motionCard").classList.toggle("d-none", nightLightMode);
  document.getElementById("sensorLabel").textContent = "Ambient light";

  if (!data.device_online) {
    for (const id of ["sensorValue", "temperature", "humidity", "motionValue"]) {
      document.getElementById(id).textContent = "--";
    }
    return;
  }

  document.getElementById("temperature").textContent =
    data.temperature === null ? "--" : `${data.temperature.toFixed(1)} °C`;
  document.getElementById("humidity").textContent =
    data.humidity === null ? "--" : `${data.humidity.toFixed(0)} %`;

  // The bedside lamp is on when the light matches the level the parent measured
  const lampOn = nightLightMode && data.light_level !== null && data.light_level > 0
    && data.light_level === data.night_light_level;
  document.getElementById("sensorValue").textContent = data.light_label;
  document.getElementById("sensorHint").textContent = lampOn
    ? "Your child may be awake"
    : data.light_level === null ? "No reading" : `Level ${data.light_level} of 3`;
  if (lampOn && !lampWasOn) {
    // Show the new wake up straight away, not at the next refresh
    setTimeout(loadWakeEvents, 1000);
  }
  lampWasOn = lampOn;
  document.getElementById("motionValue").textContent = data.motion ? "Detected" : "No motion";

  document.getElementById("moonlight").checked = data.moonlight;

  const alerts = document.getElementById("alerts");
  alerts.innerHTML = "";
  if (lampOn) {
    const lamp = document.createElement("div");
    lamp.className = "alert alert-info";
    lamp.textContent = "The bedside lamp is on. Your child may be awake.";
    alerts.appendChild(lamp);
  }
  data.warnings.forEach((text) => {
    const alert = document.createElement("div");
    alert.className = "alert alert-warning";
    alert.textContent = text;
    alerts.appendChild(alert);
  });
}

async function loadWakeEvents() {
  const response = await authFetch("/api/device/wake-events?hours=12");
  if (!response.ok) return;
  const events = await response.json();
  document.getElementById("wakeCount").textContent = events.length;
  document.getElementById("lastWake").textContent = events.length
    ? `Last one: ${formatTime(events[0].date_timestamp)}`
    : "No activity recorded";

  const list = document.getElementById("wakeList");
  list.innerHTML = "";
  if (!events.length) {
    list.innerHTML = '<li class="text-body-secondary">No activity recorded</li>';
    return;
  }
  events.forEach((event) => {
    const item = document.createElement("li");
    item.className = "mb-2";
    const how = event.source === "night_light" ? "Bedside lamp turned on" : "Motion detected";
    item.textContent = `${formatTime(event.date_timestamp)} — ${how}`;
    list.appendChild(item);
  });
}

function updateBadge(element, text, classToAdd) {
  element.textContent = text;
  element.classList.remove("bg-success", "bg-danger", "bg-secondary");
  element.classList.add(classToAdd);
}
