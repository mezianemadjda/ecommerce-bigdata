/**
 * IMPLÉMENTATION FICTIVE du client API.
 *
 * Elle expose EXACTEMENT les mêmes fonctions que httpApi.js, avec les mêmes
 * paramètres et les mêmes formats de retour. C'est ce qui permet de passer de
 * l'une à l'autre sans toucher aux pages.
 *
 * Toutes les fonctions sont "async" et attendent un petit délai, pour se
 * comporter comme un vrai appel réseau (les pages gèrent donc déjà le
 * chargement et les erreurs).
 */
import { categories, products, users as defaultUsers } from './mockData.js';

const LATENCY_MS = 200;

// Clés du localStorage utilisées par le mock
const USERS_KEY = 'mock_users';
const ORDERS_KEY = 'mock_orders';
const EVENTS_KEY = 'mock_events';
const MAX_STORED_EVENTS = 500; // limite pour ne pas remplir le localStorage

// ---------- Petits utilitaires internes ----------

/** Renvoie `value` après LATENCY_MS millisecondes (simule le réseau). */
function delay(value) {
  return new Promise((resolve) => setTimeout(() => resolve(value), LATENCY_MS));
}

/** Lit une valeur JSON du localStorage (ou `fallback` si absente ou illisible). */
function readStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function writeStorage(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

/** Comptes de démo + comptes créés par inscription. */
function allUsers() {
  return [...defaultUsers, ...readStorage(USERS_KEY, [])];
}

/** On ne renvoie jamais le mot de passe à l'interface. */
function publicUser({ password, ...rest }) {
  return rest;
}

// ---------- Catalogue ----------

export async function getCategories() {
  return delay(categories);
}

/**
 * Liste des produits, avec filtres facultatifs.
 * @param {{ category?: string, search?: string }} filters
 */
export async function getProducts({ category, search } = {}) {
  let result = products;
  if (category) {
    result = result.filter((p) => p.category === category);
  }
  if (search && search.trim()) {
    const q = search.trim().toLowerCase();
    result = result.filter(
      (p) => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q),
    );
  }
  return delay(result);
}

export async function getProduct(id) {
  const product = products.find((p) => p.id === id);
  if (!product) throw new Error('Produit introuvable');
  return delay(product);
}

// ---------- Authentification ----------
// ⚠️ Mock uniquement : les mots de passe sont stockés en clair dans le
// localStorage. En mode réel, c'est le backend qui gère tout cela.

export async function login(email, password) {
  const normalized = email.trim().toLowerCase();
  const user = allUsers().find((u) => u.email.toLowerCase() === normalized && u.password === password);
  if (!user) throw new Error('Email ou mot de passe incorrect');
  return delay({ user: publicUser(user), token: `mock-token-${user.id}` });
}

export async function register({ name, email, password }) {
  const normalized = email.trim().toLowerCase();
  if (allUsers().some((u) => u.email.toLowerCase() === normalized)) {
    throw new Error('Un compte existe déjà avec cet email');
  }
  const user = { id: `u${Date.now()}`, name: name.trim(), email: normalized, password };
  writeStorage(USERS_KEY, [...readStorage(USERS_KEY, []), user]);
  return delay({ user: publicUser(user), token: `mock-token-${user.id}` });
}

// ---------- Commandes ----------

/**
 * Enregistre une commande.
 * @param {{ userId: string, items: {productId, name, price, quantity}[], shipping: object }} order
 * @returns la commande confirmée, avec son identifiant
 */
export async function createOrder({ userId, items, shipping }) {
  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const order = {
    id: `o${Date.now()}`,
    userId,
    items,
    shipping,
    total: Math.round(total * 100) / 100,
    status: 'confirmed',
    createdAt: new Date().toISOString(),
  };
  writeStorage(ORDERS_KEY, [...readStorage(ORDERS_KEY, []), order]);
  return delay(order);
}

// ---------- Recommandations ----------

/**
 * SIMULATION de ce que renverra le pipeline Spark de Hiba.
 * Le vrai calcul se fera côté backend ; ici on imite seulement le résultat :
 *  - sur une fiche produit : les produits de la même catégorie, les mieux notés ;
 *  - sinon : les catégories que l'utilisateur a le plus consultées (d'après les
 *    événements enregistrés), puis les produits les mieux notés pour compléter.
 *
 * @returns {Promise<object[]>} une liste de produits (même format que getProducts)
 */
export async function getRecommendations({ userId, productId, limit = 4 } = {}) {
  const byRating = [...products].sort((a, b) => b.rating - a.rating);

  if (productId) {
    const current = products.find((p) => p.id === productId);
    const sameCategory = byRating.filter((p) => p.category === current?.category && p.id !== productId);
    return delay(sameCategory.slice(0, limit));
  }

  // Score par catégorie à partir de l'historique d'événements du navigateur.
  // Note : on lit seulement le champ `product_id`. Si le schéma de Yanis le
  // renomme, les recos du mock retombent simplement sur « les mieux notés ».
  const events = readStorage(EVENTS_KEY, []).filter((e) => !userId || e.user_id === userId);
  const categoryScore = {};
  for (const event of events) {
    const product = products.find((p) => p.id === event.product_id);
    if (product) categoryScore[product.category] = (categoryScore[product.category] ?? 0) + 1;
  }

  const personalized = [...byRating].sort(
    (a, b) => (categoryScore[b.category] ?? 0) - (categoryScore[a.category] ?? 0),
  );
  return delay(personalized.slice(0, limit));
}

// ---------- Événements (suivi de l'activité) ----------

/**
 * En mode mock, l'événement est affiché dans la console du navigateur (F12)
 * et conservé dans le localStorage (clé "mock_events"), pour vérifier le
 * suivi sans backend.
 * Le paramètre `endpoint` (fourni par tracking.js) ne sert qu'en mode http.
 */
export async function sendEvent(event, endpoint) {
  console.log(`[événement → ${endpoint}]`, event.event_type, event);
  const events = readStorage(EVENTS_KEY, []);
  events.push(event);
  writeStorage(EVENTS_KEY, events.slice(-MAX_STORED_EVENTS));
  return { ok: true };
}
