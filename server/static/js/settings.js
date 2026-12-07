import { authFetch, requireLogin } from "/static/js/auth.js";
import { getErrorMessage, hideModal, showError, showModal, showSuccess } from "/static/js/utils.js";

const user = await requireLogin();
let device = null;

if (user) {
  await loadDevice();
  document.getElementById("pairForm").addEventListener("submit", pairDevice);
  document.querySelectorAll('input[name="mode"]').forEach((radio) => {
    radio.addEventListener("change", () => saveMode(radio.value));
  });
  document.getElementById("measureBtn").addEventListener("click", measure);
}

async function loadDevice() {
  const response = await authFetch("/api/device");
  device = response.ok ? await response.json() : null;
  showDevice();
}

function showDevice() {
  const connected = device !== null;
  document.getElementById("pairStatus").textContent = connected
    ? `Connected to "${device.name}".`
    : "Not connected yet.";
  if (connected) {
    document.getElementById("deviceName").value = device.name;
  }
  document.getElementById("modeSection").classList.toggle("opacity-50", !connected);
  document.querySelectorAll('input[name="mode"]').forEach((radio) => {
    radio.disabled = !connected;
    radio.checked = connected && radio.value === device.mode;
  });
  const nightLight = connected && device.mode === "night_light";
  document.getElementById("nightLightSection").classList.toggle("d-none", !nightLight);
  document.getElementById("motionSection").classList.toggle("d-none", !connected || nightLight);
  if (connected) {
    document.getElementById("nightLightStatus").textContent = device.night_light_level === null
      ? "Not set up yet."
      : `Saved: light level ${device.night_light_level} of 3.`;
  }
}

async function pairDevice(event) {
  event.preventDefault();
  const name = document.getElementById("deviceName").value.trim().toLowerCase();
  const response = await authFetch("/api/device", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  if (response.ok) {
    device = await response.json();
    showDevice();
    showSuccess(`Your OwlMum "${device.name}" is connected.`);
  } else {
    showError(getErrorMessage(await response.json()));
  }
}

async function saveMode(mode) {
  const response = await authFetch("/api/device/settings", {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode }),
  });
  const note = document.getElementById("modeSaved");
  if (response.ok) {
    device = await response.json();
    showDevice();
    const name = mode === "night_light" ? "Night light mode" : "Motion mode";
    note.textContent = `Saved: ${name} is on.`;
  } else {
    note.textContent = "";
    showError(getErrorMessage(await response.json()));
  }
}

async function measure() {
  const response = await authFetch("/api/device/calibrate", { method: "POST" });
  if (!response.ok) {
    showError(getErrorMessage(await response.json()));
    return;
  }
  showModal("measuringModal");
  waitForResult();
}

async function waitForResult() {
  const response = await authFetch("/api/device/live");
  const data = await response.json();
  if (data.calibrating) {
    setTimeout(waitForResult, 1000);
    return;
  }
  hideModal("measuringModal");
  await loadDevice();
  const result = data.calibration_result;
  if (result && result.ok) {
    showSuccess(result.message);
  } else {
    showError(result ? result.message : "Something went wrong. Please try again.");
  }
}
