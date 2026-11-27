/**
 * DONNÉES FICTIVES de la boutique.
 *
 * Elles imitent ce que renverra l'API FastAPI. Quand on passe en mode "http",
 * ce fichier n'est plus utilisé.
 * ⚠️ Les noms de champs (id, name, category, price…) sont à confirmer avec
 * Tasnime : si le backend utilise d'autres noms, on les convertit dans
 * httpApi.js, pour que les pages n'aient rien à changer.
 */

export const categories = [
  { id: 'electronique', name: 'Électronique' },
  { id: 'maison', name: 'Maison' },
  { id: 'sport', name: 'Sport' },
  { id: 'livres', name: 'Livres' },
  { id: 'mode', name: 'Mode' },
];

// "emoji" sert d'illustration : pas d'images à télécharger ni d'hébergement à prévoir.
export const products = [
  { id: 'p1', name: 'Casque audio sans fil', category: 'electronique', price: 79.9, rating: 4.5, stock: 25, emoji: '🎧', description: 'Casque Bluetooth à réduction de bruit, 30 h d\'autonomie.' },
  { id: 'p2', name: 'Montre connectée', category: 'electronique', price: 129, rating: 4.2, stock: 12, emoji: '⌚', description: 'Suivi de l\'activité, du sommeil et notifications du téléphone.' },
  { id: 'p3', name: 'Enceinte portable', category: 'electronique', price: 49.5, rating: 4.4, stock: 40, emoji: '🔊', description: 'Enceinte étanche, son à 360°, 12 h d\'autonomie.' },
  { id: 'p4', name: 'Clavier mécanique', category: 'electronique', price: 89, rating: 4.7, stock: 18, emoji: '⌨️', description: 'Clavier compact rétroéclairé, touches silencieuses.' },
  { id: 'p5', name: 'Lampe de bureau LED', category: 'maison', price: 34.9, rating: 4.1, stock: 30, emoji: '💡', description: 'Lampe orientable, 3 températures de couleur, port USB.' },
  { id: 'p6', name: 'Cafetière italienne', category: 'maison', price: 27, rating: 4.6, stock: 22, emoji: '☕', description: 'Cafetière en aluminium, 6 tasses, compatible tous feux.' },
  { id: 'p7', name: 'Plante d\'intérieur', category: 'maison', price: 19.9, rating: 4.3, stock: 15, emoji: '🪴', description: 'Plante facile d\'entretien, livrée avec son pot.' },
  { id: 'p8', name: 'Bougie parfumée', category: 'maison', price: 14.5, rating: 3.9, stock: 50, emoji: '🕯️', description: 'Cire végétale, parfum vanille, 40 h de combustion.' },
  { id: 'p9', name: 'Tapis de yoga', category: 'sport', price: 29.9, rating: 4.4, stock: 35, emoji: '🧘', description: 'Tapis antidérapant de 6 mm, sangle de transport incluse.' },
  { id: 'p10', name: 'Haltères réglables', category: 'sport', price: 64, rating: 4.5, stock: 10, emoji: '🏋️', description: 'Paire d\'haltères de 2 à 10 kg, réglage rapide.' },
  { id: 'p11', name: 'Gourde isotherme', category: 'sport', price: 22.9, rating: 4.6, stock: 60, emoji: '🥤', description: 'Garde au froid 24 h et au chaud 12 h, 750 ml.' },
  { id: 'p12', name: 'Ballon de football', category: 'sport', price: 24.5, rating: 4.0, stock: 28, emoji: '⚽', description: 'Ballon taille 5, cousu main, pour terrain naturel ou synthétique.' },
  { id: 'p13', name: 'Introduction au Big Data', category: 'livres', price: 39, rating: 4.8, stock: 20, emoji: '📘', description: 'Hadoop, Spark et l\'écosystème des données massives expliqués simplement.' },
  { id: 'p14', name: 'Le Machine Learning en pratique', category: 'livres', price: 42.5, rating: 4.6, stock: 14, emoji: '📗', description: 'Des algorithmes de recommandation jusqu\'à la mise en production.' },
  { id: 'p15', name: 'Roman policier', category: 'livres', price: 9.9, rating: 4.2, stock: 45, emoji: '📕', description: 'Une enquête haletante dans les rues de Marseille.' },
  { id: 'p16', name: 'Carnet de notes', category: 'livres', price: 7.5, rating: 4.1, stock: 80, emoji: '📓', description: 'Carnet A5 à pages pointillées, couverture rigide.' },
  { id: 'p17', name: 'Sweat à capuche', category: 'mode', price: 44.9, rating: 4.3, stock: 26, emoji: '🧥', description: 'Coton bio, coupe unisexe, plusieurs coloris.' },
  { id: 'p18', name: 'Baskets de ville', category: 'mode', price: 69, rating: 4.4, stock: 16, emoji: '👟', description: 'Baskets légères et confortables pour tous les jours.' },
  { id: 'p19', name: 'Casquette', category: 'mode', price: 17.9, rating: 3.8, stock: 38, emoji: '🧢', description: 'Casquette réglable en coton, visière incurvée.' },
  { id: 'p20', name: 'Sac à dos', category: 'mode', price: 54, rating: 4.7, stock: 20, emoji: '🎒', description: 'Sac de 20 L avec compartiment ordinateur et poche antivol.' },
];

// Compte de démonstration, toujours disponible en mode mock.
// Les comptes créés via « Inscription » sont ajoutés dans le localStorage (voir mockApi.js).
export const users = [
  { id: 'u1', name: 'Compte démo', email: 'demo@boutique.fr', password: 'demo123' },
];
