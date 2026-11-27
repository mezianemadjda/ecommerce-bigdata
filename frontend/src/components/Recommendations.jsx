/**
 * Bloc « Recommandé pour vous ».
 *  - sur l'accueil : <Recommendations />  → recos selon l'utilisateur
 *  - sur une fiche : <Recommendations productId="p3" /> → produits proches
 * Les données viennent de getRecommendations (mock aujourd'hui, pipeline
 * Spark de Hiba plus tard). Si la liste est vide, le bloc ne s'affiche pas.
 */
import { useEffect, useState } from 'react';
import { getRecommendations } from '../api/index.js';
import { useAuth } from '../context/AuthContext.jsx';
import ProductCard from './ProductCard.jsx';

export default function Recommendations({ productId, title = 'Recommandé pour vous', limit = 4 }) {
  const { user } = useAuth();
  const [products, setProducts] = useState([]);

  useEffect(() => {
    // "cancelled" évite d'afficher une réponse arrivée trop tard, par exemple
    // si l'on est passé à une autre fiche produit entre-temps.
    let cancelled = false;
    getRecommendations({ userId: user?.id, productId, limit })
      .then((list) => { if (!cancelled) setProducts(list); })
      .catch(() => { if (!cancelled) setProducts([]); }); // sans recos, la page reste utilisable
    return () => { cancelled = true; };
  }, [user?.id, productId, limit]);

  if (products.length === 0) return null;

  return (
    <section className="section">
      <h2>{title}</h2>
      <div className="grid">
        {products.map((product) => <ProductCard key={product.id} product={product} />)}
      </div>
    </section>
  );
}
