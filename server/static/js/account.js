import { authFetch, clearUserCache, logout, requireLogin } from "/static/js/auth.js";
import { getErrorMessage, showError, showSuccess } from "/static/js/utils.js";

let user = await requireLogin();

if (user) {
  showUser();
  document.getElementById("profileForm").addEventListener("submit", saveProfile);
  document.getElementById("pictureForm").addEventListener("submit", uploadPicture);
  document.getElementById("deleteBtn").addEventListener("click", deleteAccount);
}

function showUser() {
  document.getElementById("profileImage").src = user.image_path;
  document.getElementById("navAvatar").src = user.image_path;
  document.getElementById("profileUsername").textContent = user.full_name || "My account";
  for (const field of ["email", "full_name", "child_name", "child_age"]) {
    document.getElementById(field).value = user[field] ?? "";
  }
  document.getElementById("has_pets").checked = user.has_pets;
}

async function saveProfile(event) {
  event.preventDefault();
  const childAge = document.getElementById("child_age").value;
  const update = {
    email: document.getElementById("email").value.trim(),
    full_name: document.getElementById("full_name").value.trim() || null,
    child_name: document.getElementById("child_name").value.trim() || null,
    child_age: childAge === "" ? null : Number(childAge),
    has_pets: document.getElementById("has_pets").checked,
  };
  const response = await authFetch(`/api/user/${user.id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(update),
  });
  if (response.ok) {
    user = await response.json();
    clearUserCache();
    showUser();
    document.getElementById("navUsername").textContent = user.full_name || "My account";
    showSuccess("Your profile is saved.");
  } else {
    showError(getErrorMessage(await response.json()));
  }
}

async function uploadPicture(event) {
  event.preventDefault();
  const formData = new FormData(event.target);
  const response = await authFetch(`/api/user/${user.id}/picture`, { method: "POST", body: formData });
  if (response.ok) {
    user = await response.json();
    clearUserCache();
    showUser();
    event.target.reset();
    showSuccess("Your photo is updated.");
  } else {
    showError(getErrorMessage(await response.json()));
  }
}

async function deleteAccount() {
  if (!window.confirm("Delete your OwlMum account and all its data?")) {
    return;
  }
  const response = await authFetch(`/api/user/${user.id}`, { method: "DELETE" });
  if (response.ok) {
    logout();
  } else {
    showError(getErrorMessage(await response.json()));
  }
}
