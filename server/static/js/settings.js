import { authFetch, requireLogin } from "/static/js/auth.js";
import { getErrorMessage, hideModal, showError, showModal, showSuccess } from "/static/js/utils.js";

const user = await requireLogin();
let device = null;

if (user) {
  await loadDevice();
  document.getElementById("pairForm").addEventListener("submit", pairDevice);
  document.querySelectorAll('input[name="mode"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      document.getElementById("modeSaved").textContent = "Not saved yet.";
      showModeSections(radio.value);
    });
  });
  document.getElementById("saveModeBtn").addEventListener("click", saveMode);
  document.getElementById("measureBtn").addEventListener("click", measure);
  document.getElementById("disconnectBtn").addEventListener("click", disconnectDevice);
  document.getElementById("measureNowBtn").addEventListener("click", () => {
    document.getElementById("nightLightSection").scrollIntoView({ behavior: "smooth" });
  });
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
  showModeSections(connected ? device.mode : null);
  document.getElementById("disconnectBtn").classList.toggle("d-none", !connected);
  document.getElementById("disconnectHelp").classList.toggle("d-none", !connected);
  document.getElementById("nightLightStatus").textContent = !connected || device.night_light_level === null
    ? "Not set up yet."
    : `Saved: light level ${device.night_light_level} of 3.`;
}

// A pop-up with a "Go to dashboard" button, and "Measure now" when it helps
function showSettingsModal(title, message, offerMeasure) {
  document.getElementById("settingsModalTitle").textContent = title;
  document.getElementById("settingsModalMessage").textContent = message;
  document.getElementById("measureNowBtn").classList.toggle("d-none", !offerMeasure);
  showModal("settingsModal");
}

// Night light mode shows the Measure step, Motion mode shows where to place the sensor
function showModeSections(mode) {
  document.getElementById("nightLightSection").classList.toggle("d-none", mode !== "night_light");
  document.getElementById("motionSection").classList.toggle("d-none", mode !== "motion");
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

async function saveMode() {
  if (device === null) {
    showError("Connect your device first.");
    return;
  }
  const mode = document.querySelector('input[name="mode"]:checked').value;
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
    if (mode === "night_light") {
      showSettingsModal("Settings saved",
        "Night light mode is on. Now measure your night light: turn on only the night light and press Measure light level.",
        true);
    } else {
      showSettingsModal("Settings saved", "Motion mode is on. You can see the room on your dashboard.", false);
    }
  } else {
    note.textContent = "";
    showError(getErrorMessage(await response.json()));
  }
}

async function disconnectDevice() {
  if (!confirmDisconnect()) return;
  const response = await authFetch("/api/device", { method: "DELETE" });
  if (response.ok) {
    device = null;
    document.getElementById("deviceName").value = "";
    document.getElementById("modeSaved").textContent = "";
    showDevice();
    showSuccess("Your OwlMum is disconnected. You can now connect it to another account.");
  } else {
    showError(getErrorMessage(await response.json()));
  }
}

function confirmDisconnect() {
  const button = document.getElementById("disconnectBtn");
  if (button.dataset.confirm === "yes") return true;
  button.dataset.confirm = "yes";
  button.textContent = "Press again to disconnect";
  setTimeout(() => {
    button.dataset.confirm = "";
    button.textContent = "Disconnect device";
  }, 4000);
  return false;
}

async function measure() {
  if (device === null) {
    showError("Connect your device first.");
    return;
  }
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
    showSettingsModal("Night light measured", result.message, false);
  } else {
    showError(result ? result.message : "Something went wrong. Please try again.");
  }
}
