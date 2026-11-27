/**
 * ÉTAT PARTAGÉ : panier.
 *
 * Le panier est une liste de lignes { product, quantity }, sauvegardée dans le
 * localStorage pour survivre à un rechargement de page.
 * C'est aussi ici qu'est envoyé l'événement "add_to_cart" : quelle que soit la
 * page d'où l'on ajoute un produit, l'événement part toujours.
 */
import { createContext, useContext, useEffect, useState } from 'react';
import { useAuth } from './AuthContext.jsx';
import { trackAddToCart } from '../tracking.js';

const STORAGE_KEY = 'cart';

const CartContext = createContext(null);

function loadCart() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) ?? [];
  } catch {
    return [];
  }
}

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [items, setItems] = useState(loadCart);

  // À chaque modification du panier, on le sauvegarde.
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  }, [items]);

  function addToCart(product, quantity = 1) {
    setItems((current) => {
      const existing = current.find((line) => line.product.id === product.id);
      if (existing) {
        return current.map((line) =>
          line.product.id === product.id ? { ...line, quantity: line.quantity + quantity } : line,
        );
      }
      return [...current, { product, quantity }];
    });
    // Envoyé EN DEHORS de setItems : React peut appeler la fonction passée à
    // setItems deux fois en développement, ce qui enverrait l'événement en double.
    trackAddToCart(product, quantity, user?.id);
  }

  function removeFromCart(productId) {
    setItems((current) => current.filter((line) => line.product.id !== productId));
  }

  function updateQuantity(productId, quantity) {
    if (quantity < 1) return removeFromCart(productId);
    setItems((current) =>
      current.map((line) => (line.product.id === productId ? { ...line, quantity } : line)),
    );
  }

  function clearCart() {
    setItems([]);
  }

  // Valeurs calculées à partir des lignes (pas besoin de les stocker à part).
  const count = items.reduce((sum, line) => sum + line.quantity, 0);
  const total = items.reduce((sum, line) => sum + line.product.price * line.quantity, 0);

  const value = { items, count, total, addToCart, removeFromCart, updateQuantity, clearCart };
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

/** À utiliser dans un composant : const { items, addToCart } = useCart(); */
export function useCart() {
  const context = useContext(CartContext);
  if (!context) throw new Error('useCart doit être utilisé dans <CartProvider>');
  return context;
}
