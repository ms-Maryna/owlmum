const heartBeatRate = 2000;
let aliveTimestamp = Date.now();
let waitingForCalibration = false;

document.addEventListener("DOMContentLoaded", () =>{
	const connectionBadge = document.getElementById("connection_badge");
	const moonlightSwitch = document.getElementById("moonlight");

	moonlightSwitch.addEventListener("change", (e) =>{
		const state = e.target.checked ? "on" : "off";
		sendEvent(`${e.target.id}-${state}`);
	});

	document.getElementById("calibrate_button").addEventListener("click", () =>{
		showModal("calibrateModal");
	});

	document.getElementById("measure_button").addEventListener("click", () =>{
		startCalibration();
	});

	setTimeout(() => checkConnectionTimeout(connectionBadge), heartBeatRate);
	pollServer();
});

function checkConnectionTimeout(connectionBadge){
	const currentTime = Date.now();

	if(currentTime - aliveTimestamp > heartBeatRate + 1000)
	{
		updateBadge(connectionBadge, "Server offline", "bg-danger", "bg-success", "bg-secondary");
	}
	setTimeout(() => checkConnectionTimeout(connectionBadge), heartBeatRate);
}

function pollServer()
{
	fetch('/keep_alive')
		.then(response => {
			if(response.status === 401) {
				window.location.href = "/login";
				throw new Error("Not logged in");
			}
			if(!response.ok) throw new Error("Server error");
			aliveTimestamp = Date.now();
			return response.json();
		})
		.then(data => showData(data))
	.catch(error =>
		{
			console.error("Polling failed:", error);
		})
	.finally(() =>
		{
			setTimeout(() => pollServer(), heartBeatRate);
		});
}

function showData(data)
{
	const connectionBadge = document.getElementById("connection_badge");
	const lightBadge = document.getElementById("light_badge");

	showNightLightStatus(data);
	showCalibrationResult(data);
	showAlert(data.latest_alert);

	if(data.device_online)
	{
		updateBadge(connectionBadge, "Online", "bg-success", "bg-danger", "bg-secondary");
	}
	else
	{
		updateBadge(connectionBadge, "Offline", "bg-danger", "bg-success", "bg-secondary");
		updateBadge(lightBadge, "Unknown", "bg-secondary", "bg-warning", "bg-dark", "bg-info");
		return;
	}

	document.getElementById("temperature").innerText =
		data.temperature === null ? "--" : `${data.temperature.toFixed(1)} °C`;
	document.getElementById("humidity").innerText =
		data.humidity === null ? "--" : `${data.humidity.toFixed(1)} %`;

	if(data.light_level === 0)
	{
		updateBadge(lightBadge, data.light_label, "bg-dark", "bg-warning", "bg-secondary", "bg-info");
	}
	else if(data.light_label === "Night light")
	{
		updateBadge(lightBadge, data.light_label, "bg-info", "bg-warning", "bg-secondary", "bg-dark");
	}
	else
	{
		updateBadge(lightBadge, data.light_label, "bg-warning", "bg-dark", "bg-secondary", "bg-info");
	}

	document.getElementById("moonlight").checked = data.moonlight;

	const warnings = document.getElementById("warnings");
	warnings.innerHTML = "";
	data.warnings.forEach(text => {
		const alert = document.createElement("div");
		alert.className = "alert alert-warning";
		alert.innerText = text;
		warnings.appendChild(alert);
	});
}

function showNightLightStatus(data)
{
	const status = document.getElementById("night_light_status");
	if(data.calibrating)
	{
		status.innerText = "Measuring...";
	}
	else if(data.night_light_level === null)
	{
		status.innerText = "Not set up yet";
	}
	else
	{
		status.innerText = `Set up, light level ${data.night_light_level} of 3`;
	}
}

function showCalibrationResult(data)
{
	if(!waitingForCalibration || data.calibrating || data.calibration_result === null)
	{
		return;
	}
	waitingForCalibration = false;
	document.getElementById("measure_button").disabled = false;
	if(data.calibration_result.ok)
	{
		showSuccess(data.calibration_result.message);
	}
	else
	{
		showError(data.calibration_result.message);
	}
}

function showAlert(latestAlert)
{
	const alerts = document.getElementById("alerts");
	alerts.innerHTML = "";
	if(latestAlert === null) return;

	const alertTime = new Date(latestAlert.time);
	if(Date.now() - alertTime.getTime() > 30 * 60 * 1000) return;

	const alert = document.createElement("div");
	alert.className = "alert alert-info";
	alert.innerText = `${latestAlert.message} at ${alertTime.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})}`;
	alerts.appendChild(alert);
}

async function startCalibration()
{
	document.getElementById("measure_button").disabled = true;
	const response = await fetch("/status=calibrate-start", {method:"POST"});
	hideModal("calibrateModal");
	if(!response.ok)
	{
		document.getElementById("measure_button").disabled = false;
		showError(await getErrorMessage(response));
		return;
	}
	waitingForCalibration = true;
}

function sendEvent(value)
{
	fetch(`/status=${value}`, {method:"POST"})
		.catch(error => console.error("Failed to send command: ", error));
}

function updateBadge(element, text, classToAdd, ...classesToRemove)
{
	if(element.innerText !== text)
	{
		element.innerText = text;
	}
	classesToRemove.forEach(cls => element.classList.remove(cls));
	element.classList.add(classToAdd);
}
