const heartBeatRate = 2000;
let aliveTimestamp = Date.now();

document.addEventListener("DOMContentLoaded", () =>{
	const connectionBadge = document.getElementById("connection_badge");
	const moonlightSwitch = document.getElementById("moonlight");

	moonlightSwitch.addEventListener("change", (e) =>{
		const state = e.target.checked ? "on" : "off";
		sendEvent(`${e.target.id}-${state}`);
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
	const motionBadge = document.getElementById("motion_badge");
	const lightBadge = document.getElementById("light_badge");

	if(data.device_online)
	{
		updateBadge(connectionBadge, "Online", "bg-success", "bg-danger", "bg-secondary");
	}
	else
	{
		updateBadge(connectionBadge, "Offline", "bg-danger", "bg-success", "bg-secondary");
		updateBadge(motionBadge, "Unknown", "bg-secondary", "bg-success", "bg-danger");
		updateBadge(lightBadge, "Unknown", "bg-secondary", "bg-warning", "bg-dark");
		return;
	}

	document.getElementById("temperature").innerText =
		data.temperature === null ? "--" : `${data.temperature.toFixed(1)} °C`;
	document.getElementById("humidity").innerText =
		data.humidity === null ? "--" : `${data.humidity.toFixed(1)} %`;

	if(data.motion === 1)
	{
		updateBadge(motionBadge, "Moving", "bg-danger", "bg-success", "bg-secondary");
	}
	else
	{
		updateBadge(motionBadge, "Still", "bg-success", "bg-danger", "bg-secondary");
	}

	if(data.light === "light")
	{
		updateBadge(lightBadge, "Light on", "bg-warning", "bg-dark", "bg-secondary");
	}
	else
	{
		updateBadge(lightBadge, "Dark", "bg-dark", "bg-warning", "bg-secondary");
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
