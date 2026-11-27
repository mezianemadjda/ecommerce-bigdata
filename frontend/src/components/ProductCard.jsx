/** Carte produit cliquable, utilisée dans le catalogue et les recommandations. */
import { Link } from 'react-router-dom';
import { formatPrice } from '../format.js';

export default function ProductCard({ product }) {
  return (
    <Link to={`/produit/${product.id}`} className="card">
      {/* La classe thumb-<catégorie> donne une couleur de fond par catégorie */}
      <div className={`thumb thumb-${product.category}`} aria-hidden="true">{product.emoji}</div>
      <div className="card-body">
        <h3 className="card-title">{product.name}</h3>
        <p className="muted">★ {product.rating.toFixed(1)}</p>
        <p className="price">{formatPrice(product.price)}</p>
      </div>
    </Link>
  );
}
