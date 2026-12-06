let currentUser = null;
let fetchPromise = null;

export async function getCurrentUser() {
  if (currentUser) {
    return currentUser;
  }
  //Return in progress fetch to prevent duplicate api calls
  if (fetchPromise) {
    return fetchPromise;
  }
  const token = localStorage.getItem("access_token");
  if (!token) {
    return null;
  }
  fetchPromise = (async () => {
    try {
      const response = await fetch("/api/user/me", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });
      if (response.ok) {
        currentUser = await response.json();
        return currentUser;
      }
      localStorage.removeItem("access_token");
      return null;
    } catch (error) {
      console.error("Error fetching the current user: ", error);
      return null;
    } finally {
      fetchPromise = null;
    }
  })();
  return fetchPromise;
}

export function logout() {
  localStorage.removeItem("access_token");
  currentUser = null;
  window.location.href = "/";
}

export function getToken() {
  return localStorage.getItem("access_token");
}

export function setToken(token) {
  return localStorage.setItem("access_token", token);
}

export function clearUserCache() {
  currentUser = null;
}

// Send people who are not logged in to the login page
export async function requireLogin() {
  const user = await getCurrentUser();
  if (!user) {
    window.location.href = "/login";
    return null;
  }
  return user;
}

// fetch() with the login token added, and a redirect to /login if it expired
export async function authFetch(url, options = {}) {
  const headers = { ...(options.headers || {}), Authorization: `Bearer ${getToken()}` };
  const response = await fetch(url, { ...options, headers });
  if (response.status === 401) {
    localStorage.removeItem("access_token");
    window.location.href = "/login";
    throw new Error("Not logged in");
  }
  return response;
}
