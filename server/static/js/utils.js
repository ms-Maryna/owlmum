// Error message extraction from API responses
export function getErrorMessage(error) {
  if (typeof error.detail === "string") {
    return error.detail;
  } else if (Array.isArray(error.detail)) {
    return error.detail.map((err) => err.msg).join(". ");
  }
  return "An error occurred. Please try again.";
}

// Show a Bootstrap modal by ID
export function showModal(modalId) {
  const modal = bootstrap.Modal.getOrCreateInstance(
    document.getElementById(modalId),
  );
  modal.show();
  return modal;
}

// Hide a Bootstrap modal by ID
export function hideModal(modalId) {
  const modal = bootstrap.Modal.getInstance(document.getElementById(modalId));
  if (modal) modal.hide();
}

export function showSuccess(message) {
  document.getElementById("successMessage").textContent = message;
  return showModal("successModal");
}

export function showError(message) {
  document.getElementById("errorMessage").textContent = message;
  return showModal("errorModal");
}

export function formatTime(isoString) {
  const time = isoString.endsWith("Z") || isoString.includes("+") ? isoString : `${isoString}Z`;
  return new Date(time).toLocaleString([], {
    weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
  });
}
