/** Page d'accueil : hero, recommandations personnalisées, catégories. */
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getCategories } from '../api/index.js';
import Recommendations from '../components/Recommendations.jsx';

export default function Home() {
  const [categories, setCategories] = useState([]);

  // [] = exécuté une seule fois, à l'affichage de la page
  useEffect(() => {
    getCategories().then(setCategories).catch(() => setCategories([]));
  }, []);

  return (
    <>
      <section className="hero">
        <div>
          <p className="eyebrow">Sélection de saison</p>
          <h1>Des objets choisis, des suggestions qui vous ressemblent.</h1>
          <p className="hero-lead">
            DataShop apprend de vos visites pour vous proposer les bons produits, au bon moment.
          </p>
          <Link to="/catalogue" className="button">Découvrir le catalogue</Link>
        </div>

        {/* Visuel purement décoratif : trois vignettes réutilisant les dégradés des catégories */}
        <div className="hero-visual" aria-hidden="true">
          <div className="thumb hero-tile hero-tile-main thumb-maison">☕</div>
          <div className="thumb hero-tile thumb-livres">📘</div>
          <div className="thumb hero-tile thumb-sport">🪴</div>
        </div>
      </section>

      {/* Sans productId : recommandations basées sur l'utilisateur */}
      <Recommendations />

      <section className="section">
        <h2>Parcourir par catégorie</h2>
        <div className="category-grid">
          {categories.map((category) => (
            <Link
              key={category.id}
              to={`/catalogue?categorie=${category.id}`}
              className={`category-tile thumb-${category.id}`}
            >
              <span>{category.name}</span>
              <span className="category-arrow" aria-hidden="true">→</span>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}
