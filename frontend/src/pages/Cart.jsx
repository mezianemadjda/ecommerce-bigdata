/** Panier : lignes, modification des quantités, total, accès au paiement. */
import { Link } from 'react-router-dom';
import { useCart } from '../context/CartContext.jsx';
import { formatPrice } from '../format.js';
import QuantityPicker from '../components/QuantityPicker.jsx';

export default function Cart() {
  const { items, total, updateQuantity, removeFromCart } = useCart();

  if (items.length === 0) {
    return (
      <section className="empty">
        <h1>Votre panier est vide</h1>
        <Link to="/catalogue" className="button">Découvrir le catalogue</Link>
      </section>
    );
  }

  return (
    <section>
      <h1>Panier</h1>

      <ul className="cart-list">
        {items.map(({ product, quantity }) => (
          <li key={product.id} className="cart-item">
            <div className={`thumb thumb-small thumb-${product.category}`} aria-hidden="true">{product.emoji}</div>
            <div className="cart-item-info">
              <Link to={`/produit/${product.id}`}>{product.name}</Link>
              <span className="muted">{formatPrice(product.price)} l'unité</span>
            </div>
            {/* QuantityPicker avec min=0 : passer à 0 retire le produit */}
            <QuantityPicker
              value={quantity}
              min={0}
              max={product.stock}
              onChange={(q) => updateQuantity(product.id, q)}
            />
            <strong className="cart-item-total">{formatPrice(product.price * quantity)}</strong>
            <button type="button" className="link-button" onClick={() => removeFromCart(product.id)}>
              Retirer
            </button>
          </li>
        ))}
      </ul>

      <div className="cart-summary">
        <p>Total : <strong>{formatPrice(total)}</strong></p>
        <Link to="/paiement" className="button">Passer au paiement</Link>
      </div>
    </section>
  );
}
