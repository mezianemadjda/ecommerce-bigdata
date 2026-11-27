/**
 * IMPLÉMENTATION RÉELLE du client API : appels HTTP vers le backend FastAPI.
 *
 * Mêmes fonctions et mêmes formats de retour que mockApi.js.
 * ⚠️ Les routes ci-dessous sont des HYPOTHÈSES à valider avec Tasnime.
 * Si le backend renvoie un format différent (autres noms de champs…), on le
 * convertit ICI, et seulement ici : les pages restent inchangées.
 */

const BASE_URL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '');

// Toutes les routes au même endroit, faciles à ajuster.
const ROUTES = {
  categories: '/categories',
  products: '/products',
  product: (id) => `/products/${encodeURIComponent(id)}`,
  login: '/auth/login',
  register: '/auth/register',
  orders: '/orders',
  recommendations: '/recommendations',
};

/** Jeton de connexion, enregistré par AuthContext sous la clé "auth". */
function getToken() {
  try {
    return JSON.parse(localStorage.getItem('auth'))?.token ?? null;
  } catch {
    return null;
  }
}

/**
 * Fonction commune à tous les appels : ajoute l'URL de base, le JSON et le
 * jeton, puis transforme les erreurs HTTP en exceptions lisibles.
 */
async function request(path, { method = 'GET', body, query } = {}) {
  const url = new URL(BASE_URL + path);
  // Paramètres d'URL (?category=…) : on ignore les valeurs vides
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== undefined && value !== null && value !== '') url.searchParams.set(key, value);
  }

  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(url, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    // FastAPI renvoie en général ses erreurs sous la forme { "detail": "..." }
    const data = await response.json().catch(() => ({}));
    const detail = typeof data.detail === 'string' ? data.detail : `Erreur ${response.status}`;
    throw new Error(detail);
  }
  return response.status === 204 ? null : response.json();
}

// ---------- Catalogue ----------

export function getCategories() {
  return request(ROUTES.categories);
}

export function getProducts({ category, search } = {}) {
  return request(ROUTES.products, { query: { category, search } });
}

export function getProduct(id) {
  return request(ROUTES.product(id));
}

// ---------- Authentification ----------
// Attendu : { user: { id, name, email }, token }

export function login(email, password) {
  return request(ROUTES.login, { method: 'POST', body: { email, password } });
}

export function register({ name, email, password }) {
  return request(ROUTES.register, { method: 'POST', body: { name, email, password } });
}

// ---------- Commandes ----------

export function createOrder(order) {
  return request(ROUTES.orders, { method: 'POST', body: order });
}

// ---------- Recommandations ----------
// Attendu : une liste de produits. Si l'API de Hiba renvoie seulement des
// identifiants et des scores, c'est ici qu'on ira chercher les produits.

export function getRecommendations({ userId, productId, limit = 4 } = {}) {
  return request(ROUTES.recommendations, {
    query: { user_id: userId, product_id: productId, limit },
  });
}

// ---------- Événements ----------

/**
 * Envoie un événement au endpoint de journalisation.
 * L'endpoint est fourni par tracking.js (seul endroit où il est défini).
 * `keepalive: true` : la requête part même si l'utilisateur change de page
 * juste après (ex. clic sur « Payer » puis redirection).
 */
export async function sendEvent(event, endpoint) {
  const response = await fetch(BASE_URL + endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(event),
    keepalive: true,
  });
  if (!response.ok) throw new Error(`Événement refusé (${response.status})`);
  return { ok: true };
}
