/**
 * Paiement (SIMULÉ) : adresse de livraison + carte fictive, puis commande.
 * Événement envoyé : un "purchase" par produit, une fois la commande confirmée.
 *
 * La connexion est obligatoire : la commande doit être rattachée à un
 * utilisateur pour que les recommandations puissent en tenir compte.
 * Le numéro de carte est seulement vérifié dans le navigateur ; il n'est
 * JAMAIS envoyé au backend.
 */
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { createOrder } from '../api/index.js';
import { useAuth } from '../context/AuthContext.jsx';
import { useCart } from '../context/CartContext.jsx';
import { trackPurchase } from '../tracking.js';
import { formatPrice } from '../format.js';

/** Renvoie un message d'erreur, ou '' si le formulaire est valide. */
function validate(form) {
  if (!form.fullName.trim() || !form.address.trim() || !form.city.trim() || !form.postalCode.trim()) {
    return 'Merci de remplir tous les champs de livraison.';
  }
  if (!/^\d{16}$/.test(form.cardNumber.replace(/\s/g, ''))) {
    return 'Le numéro de carte doit contenir 16 chiffres (paiement fictif).';
  }
  return '';
}

export default function Checkout() {
  const { user } = useAuth();
  const { items, total, clearCart } = useCart();

  // Un seul objet pour tout le formulaire, mis à jour par handleChange.
  const [form, setForm] = useState({
    fullName: user?.name ?? '',
    address: '',
    city: '',
    postalCode: '',
    cardNumber: '',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [order, setOrder] = useState(null); // commande confirmée

  // Chaque champ a un attribut "name" identique à la clé dans "form".
  function handleChange(e) {
    const { name, value } = e.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault(); // empêche le rechargement de la page par le navigateur
    const message = validate(form);
    if (message) return setError(message);

    setError('');
    setSubmitting(true);
    // On envoie seulement ce dont le backend a besoin (pas la carte).
    const orderItems = items.map(({ product, quantity }) => ({
      productId: product.id,
      name: product.name,
      price: product.price,
      quantity,
    }));
    const { fullName, address, city, postalCode } = form;

    try {
      const newOrder = await createOrder({
        userId: user.id,
        items: orderItems,
        shipping: { fullName, address, city, postalCode },
      });
      // On utilise nos propres lignes : elles ne dépendent pas du format de réponse du backend.
      trackPurchase({ id: newOrder.id, items: orderItems }, user.id);
      clearCart();
      setOrder(newOrder);
    } catch (err) {
      setError(err.message || 'La commande a échoué, réessayez.');
    } finally {
      setSubmitting(false);
    }
  }

  // --- Les différents affichages possibles ---

  if (order) {
    return (
      <section className="empty">
        <h1>Merci pour votre commande !</h1>
        <p>Commande n° <strong>{order.id}</strong> confirmée.</p>
        <Link to="/" className="button">Retour à l'accueil</Link>
      </section>
    );
  }

  if (!user) {
    return (
      <section className="empty">
        <h1>Connectez-vous pour payer</h1>
        <p className="muted">Votre panier est conservé.</p>
        {/* redirect : après connexion, on revient directement ici */}
        <Link to="/connexion?redirect=/paiement" className="button">Se connecter</Link>
      </section>
    );
  }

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
      <h1>Paiement</h1>

      <div className="checkout">
        <form className="form" onSubmit={handleSubmit} noValidate>
          <h2>Livraison</h2>
          <label>
            Nom complet
            <input name="fullName" value={form.fullName} onChange={handleChange} autoComplete="name" />
          </label>
          <label>
            Adresse
            <input name="address" value={form.address} onChange={handleChange} autoComplete="street-address" />
          </label>
          <div className="form-row">
            <label>
              Code postal
              <input name="postalCode" value={form.postalCode} onChange={handleChange} autoComplete="postal-code" />
            </label>
            <label>
              Ville
              <input name="city" value={form.city} onChange={handleChange} autoComplete="address-level2" />
            </label>
          </div>

          <h2>Paiement fictif</h2>
          <label>
            Numéro de carte (16 chiffres, inventés)
            <input
              name="cardNumber"
              value={form.cardNumber}
              onChange={handleChange}
              inputMode="numeric"
              placeholder="4242 4242 4242 4242"
              autoComplete="off"
            />
          </label>

          {error && <p className="error">{error}</p>}
          <button type="submit" className="button" disabled={submitting}>
            {submitting ? 'Validation…' : `Payer ${formatPrice(total)}`}
          </button>
        </form>

        <aside className="summary">
          <h2>Récapitulatif</h2>
          <ul>
            {items.map(({ product, quantity }) => (
              <li key={product.id}>
                <span>{quantity} × {product.name}</span>
                <span>{formatPrice(product.price * quantity)}</span>
              </li>
            ))}
          </ul>
          <p className="summary-total">
            <span>Total</span>
            <strong>{formatPrice(total)}</strong>
          </p>
        </aside>
      </div>
    </section>
  );
}
