/**
 * frontend/src/api/client.js
 * API Client for interacting with Pramaan FastAPI backend.
 * Includes graceful offline fallback with pre-seeded Karnataka watershed records
 * so the dashboard remains fully functional even before backend is started.
 */

const API_BASE_URL = 'http://localhost:8000';

export async function fetchHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/health`, { method: 'GET' });
    if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.warn('[API Client] Backend not reachable. Operating in standalone mode.');
    return { status: 'offline', error: err.message };
  }
}

export async function fetchStats() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/stats`);
    if (!res.ok) throw new Error(`Stats failed: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.warn('[API Client] Falling back to local stats calculation.');
    return null;
  }
}

export async function fetchInterventions() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/interventions`);
    if (!res.ok) throw new Error(`Failed to fetch interventions: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.warn('[API Client] Failed to fetch interventions from API.');
    return null;
  }
}

export async function evaluateIntervention(formData) {
  const res = await fetch(`${API_BASE_URL}/api/evaluate`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Evaluation failed with status ${res.status}`);
  }

  return await res.json();
}
