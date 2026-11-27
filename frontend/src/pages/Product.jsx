/**
 * Fiche produit : détails, ajout au panier, produits recommandés.
 * Événement envoyé : "view" à chaque affichage d'un produit.
 * (L'événement "add_to_cart" est envoyé par CartContext.)
 */
import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getProduct } from '../api/index.js';
import { useAuth } from '../context/AuthContext.jsx';
import { useCart } from '../context/CartContext.jsx';
import { trackView } from '../tracking.js';
import { formatPrice } from '../format.js';
import QuantityPicker from '../components/QuantityPicker.jsx';
import Recommendations from '../components/Recommendations.jsx';

export default function Product() {
  const { id } = useParams(); // le ":id" de la route /produit/:id
  const { user } = useAuth();
  const { addToCart } = useCart();

  const [product, setProduct] = useState(null);
  const [status, setStatus] = useState('loading'); // 'loading' | 'ready' | 'error'
  const [quantity, setQuantity] = useState(1);
  const [added, setAdded] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setStatus('loading');
    setQuantity(1);
    setAdded(false);

    getProduct(id)
      .then((p) => {
        if (cancelled) return;
        setProduct(p);
        setStatus('ready');
        // Envoyé une seule fois par affichage : en développement, React lance
        // l'effet deux fois, mais le premier passage est annulé (cancelled).
        trackView(p, user?.id);
      })
      .catch(() => { if (!cancelled) setStatus('error'); });

    return () => { cancelled = true; };
    // On ne relance l'effet que si le produit change (pas à la connexion).
  }, [id]);

  if (status === 'loading') return <p className="muted">Chargement…</p>;
  if (status === 'error') {
    return (
      <section className="empty">
        <h1>Produit introuvable</h1>
        <Link to="/catalogue" className="button">Retour au catalogue</Link>
      </section>
    );
  }

  function handleAdd() {
    addToCart(product, quantity);
    setAdded(true);
  }

  return (
    <>
      <Link to="/catalogue" className="back-link">← Retour au catalogue</Link>

      <section className="product-detail">
        <div className={`thumb thumb-large thumb-${product.category}`} aria-hidden="true">{product.emoji}</div>

        <div className="product-info">
          <h1>{product.name}</h1>
          <p className="muted">★ {product.rating.toFixed(1)} · {product.stock} en stock</p>
          <p className="price price-large">{formatPrice(product.price)}</p>
          <p>{product.description}</p>

          <div className="buy-row">
            <QuantityPicker value={quantity} onChange={setQuantity} max={product.stock} />
            <button type="button" className="button" onClick={handleAdd}>Ajouter au panier</button>
          </div>
          {added && (
            <p className="success">
              Ajouté au panier ✓ <Link to="/panier">Voir le panier</Link>
            </p>
          )}
        </div>
      </section>

      <Recommendations productId={product.id} title="Vous aimerez aussi" />
    </>
  );
}
