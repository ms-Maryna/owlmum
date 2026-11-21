// Get a readable error message from an API response
async function getErrorMessage(response)
{
	try
	{
		const body = await response.json();
		if(typeof body.detail === "string") return body.detail;
		if(Array.isArray(body.detail)) return body.detail.map(error => error.msg).join(", ");
	}
	catch(error)
	{
		// The response was not JSON
	}
	return `Request failed with status ${response.status}`;
}

// Show a Bootstrap modal by its id
function showModal(modalId)
{
	const modal = bootstrap.Modal.getOrCreateInstance(document.getElementById(modalId));
	modal.show();
}

// Hide a Bootstrap modal by its id
function hideModal(modalId)
{
	const modal = bootstrap.Modal.getInstance(document.getElementById(modalId));
	if(modal) modal.hide();
}

function showSuccess(message)
{
	document.getElementById("successMessage").innerText = message;
	showModal("successModal");
}

function showError(message)
{
	document.getElementById("errorMessage").innerText = message;
	showModal("errorModal");
}
