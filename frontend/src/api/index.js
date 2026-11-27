/**
 * POINT D'ENTRÉE UNIQUE du client API.
 *
 * Les pages et composants importent TOUJOURS depuis ce fichier :
 *     import { getProducts } from '../api/index.js';
 * et jamais directement mockApi.js ou httpApi.js.
 *
 * Le choix entre données fictives et API réelle se fait avec la variable
 * d'environnement VITE_API_MODE (fichier .env) :
 *     VITE_API_MODE=mock  → mockApi.js (par défaut)
 *     VITE_API_MODE=http  → httpApi.js
 */
import * as mockApi from './mockApi.js';
import * as httpApi from './httpApi.js';

export const API_MODE = import.meta.env.VITE_API_MODE === 'http' ? 'http' : 'mock';

const api = API_MODE === 'http' ? httpApi : mockApi;

export const {
  getCategories,
  getProducts,
  getProduct,
  login,
  register,
  createOrder,
  getRecommendations,
  sendEvent,
} = api;
