/**
 * Catalogue : liste des produits, avec filtre par catégorie et recherche.
 *
 * Les filtres sont stockés dans l'URL (?categorie=sport&q=ballon) plutôt que
 * dans un useState : on peut partager le lien, et le bouton « Retour » du
 * navigateur restaure les filtres.
 */
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { getCategories, getProducts } from '../api/index.js';
import ProductCard from '../components/ProductCard.jsx';

export default function Catalog() {
  const [searchParams, setSearchParams] = useSearchParams();
  const category = searchParams.get('categorie') ?? '';
  const search = searchParams.get('q') ?? '';

  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [status, setStatus] = useState('loading'); // 'loading' | 'ready' | 'error'

  useEffect(() => {
    getCategories().then(setCategories).catch(() => setCategories([]));
  }, []);

  // On recharge les produits à chaque changement de filtre.
  useEffect(() => {
    let cancelled = false; // ignore une réponse arrivée après un nouveau filtre
    setStatus('loading');
    getProducts({ category, search })
      .then((list) => {
        if (cancelled) return;
        setProducts(list);
        setStatus('ready');
      })
      .catch(() => { if (!cancelled) setStatus('error'); });
    return () => { cancelled = true; };
  }, [category, search]);

  /** Met à jour un paramètre de l'URL (et le supprime s'il est vide). */
  function updateFilter(name, value) {
    const next = new URLSearchParams(searchParams);
    if (value) next.set(name, value);
    else next.delete(name);
    setSearchParams(next, { replace: true }); // replace : pas une entrée d'historique par lettre tapée
  }

  return (
    <section>
      <h1>Catalogue</h1>

      <div className="filters">
        <input
          type="search"
          placeholder="Rechercher un produit…"
          value={search}
          onChange={(e) => updateFilter('q', e.target.value)}
          aria-label="Rechercher"
        />
        <select value={category} onChange={(e) => updateFilter('categorie', e.target.value)} aria-label="Catégorie">
          <option value="">Toutes les catégories</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </div>

      {status === 'loading' && <p className="muted">Chargement…</p>}
      {status === 'error' && <p className="error">Impossible de charger le catalogue.</p>}
      {status === 'ready' && products.length === 0 && <p className="muted">Aucun produit ne correspond à votre recherche.</p>}
      {status === 'ready' && products.length > 0 && (
        <>
          <p className="muted">{products.length} produit{products.length > 1 ? 's' : ''}</p>
          <div className="grid">
            {products.map((product) => <ProductCard key={product.id} product={product} />)}
          </div>
        </>
      )}
    </section>
  );
}
