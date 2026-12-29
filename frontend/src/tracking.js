/**
 * SUIVI DES ÉVÉNEMENTS (vues, ajouts au panier, achats).
 *
 * ⚠️ C'est le SEUL fichier à modifier quand le schéma de Yanis sera figé :
 *   - EVENTS_ENDPOINT : le nom de l'endpoint de journalisation ;
 *   - buildEvent()    : la forme exacte de l'événement envoyé.
 * Les pages n'appellent que trackView / trackAddToCart / trackPurchase.
 *
 * Schéma PROVISOIRE :
 * {
 *   event_type: "view" | "add_to_cart" | "purchase",
 *   user_id:    string | null,   // null si visiteur non connecté
 *   session_id: string,          // identifie la visite (même onglet)
 *   product_id: string,
 *   quantity:   number,
 *   price:      number,          // prix unitaire
 *   order_id:   string | null,   // seulement pour "purchase"
 *   timestamp:  string           // date ISO 8601, ex. "2026-11-27T15:04:05.000Z"
 * }
 */
import { sendEvent } from './api/index.js';

export const EVENTS_ENDPOINT = '/events';

export const EVENT_TYPES = {
  VIEW: 'view',
  ADD_TO_CART: 'add_to_cart',
  PURCHASE: 'purchase',
};

const SESSION_KEY = 'session_id';

// ---------- Consentement ----------

const CONSENT_KEY = 'consent';

/** Choix du visiteur : 'accepted', 'refused', ou null s'il n'a pas encore choisi. */
export function getConsent() {
  return localStorage.getItem(CONSENT_KEY);
}

export function setConsent(accepted) {
  localStorage.setItem(CONSENT_KEY, accepted ? 'accepted' : 'refused');
  // Après un refus, l'identifiant de session n'a plus de raison d'exister.
  if (!accepted) sessionStorage.removeItem(SESSION_KEY);
}

// ---------- Construction et envoi ----------

/**
 * Identifiant de session : créé à la première visite et gardé dans le
 * sessionStorage (il disparaît à la fermeture de l'onglet).
 */
function getSessionId() {
  let id = sessionStorage.getItem(SESSION_KEY);
  if (!id) {
    // crypto.randomUUID n'existe qu'en HTTPS ou sur localhost : solution de
    // secours pour un test sur téléphone via l'adresse IP du PC.
    id = crypto.randomUUID?.() ?? `s-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    sessionStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

/** Construit l'événement au format attendu par le backend. */
function buildEvent(eventType, { userId, productId, quantity, price, orderId }) {
  return {
    event_type: eventType,
    user_id: userId ?? null,
    session_id: getSessionId(),
    product_id: productId,
    quantity,
    price,
    order_id: orderId ?? null,
    timestamp: new Date().toISOString(),
  };
}

/**
 * Envoie un événement, seulement si le visiteur a accepté le suivi. Tous les
 * événements passent par ici : c'est le seul endroit à contrôler.
 * Une erreur de suivi ne doit JAMAIS bloquer l'achat :
 * on se contente de l'afficher dans la console.
 */
async function track(eventType, data) {
  if (getConsent() !== 'accepted') return;
  try {
    await sendEvent(buildEvent(eventType, data), EVENTS_ENDPOINT);
  } catch (error) {
    console.warn('[tracking] événement non envoyé :', error);
  }
}

// ---------- Fonctions appelées par l'interface ----------

/** Affichage d'une fiche produit. */
export function trackView(product, userId) {
  return track(EVENT_TYPES.VIEW, { userId, productId: product.id, quantity: 1, price: product.price });
}

/** Ajout au panier. */
export function trackAddToCart(product, quantity, userId) {
  return track(EVENT_TYPES.ADD_TO_CART, { userId, productId: product.id, quantity, price: product.price });
}

/** Commande validée : un événement "purchase" par produit acheté. */
export function trackPurchase(order, userId) {
  return Promise.all(
    order.items.map((item) =>
      track(EVENT_TYPES.PURCHASE, {
        userId,
        productId: item.productId,
        quantity: item.quantity,
        price: item.price,
        orderId: order.id,
      }),
    ),
  );
}
