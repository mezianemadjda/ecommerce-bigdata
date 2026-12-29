/**
 * Structure générale de l'application :
 *  - les "Providers" rendent la connexion et le panier accessibles partout
 *    (CartProvider est à l'intérieur d'AuthProvider car il a besoin de
 *    l'utilisateur pour les événements) ;
 *  - <Routes> associe chaque adresse à une page.
 */
import { useEffect, useState } from 'react';
import { Link, Route, Routes, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.jsx';
import { CartProvider } from './context/CartContext.jsx';
import { API_MODE } from './api/index.js';
import { getConsent, setConsent } from './tracking.js';
import Header from './components/Header.jsx';
import ConsentBanner from './components/ConsentBanner.jsx';
import Home from './pages/Home.jsx';
import Catalog from './pages/Catalog.jsx';
import Product from './pages/Product.jsx';
import Cart from './pages/Cart.jsx';
import Checkout from './pages/Checkout.jsx';
import Login from './pages/Login.jsx';

/** Remonte en haut de la page à chaque changement d'adresse. */
function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
}

function NotFound() {
  return (
    <section className="empty">
      <h1>Page introuvable</h1>
      <Link to="/" className="button">Retour à l'accueil</Link>
    </section>
  );
}

export default function App() {
  // Le bandeau s'affiche tant que le visiteur n'a pas fait son choix.
  const [showConsent, setShowConsent] = useState(() => getConsent() === null);

  function handleConsent(accepted) {
    setConsent(accepted);
    setShowConsent(false);
  }

  return (
    <AuthProvider>
      <CartProvider>
        <ScrollToTop />
        <Header />

        <main className="container main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/catalogue" element={<Catalog />} />
            <Route path="/produit/:id" element={<Product />} />
            <Route path="/panier" element={<Cart />} />
            <Route path="/paiement" element={<Checkout />} />
            <Route path="/connexion" element={<Login />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>

        <footer className="footer">
          <div className="container">
            Projet universitaire — Commerce Électronique dans le Big Data · données : {API_MODE}
            {' · '}
            <button type="button" className="link-button" onClick={() => setShowConsent(true)}>
              Gérer le suivi
            </button>
          </div>
        </footer>

        {showConsent && <ConsentBanner onChoice={handleConsent} />}
      </CartProvider>
    </AuthProvider>
  );
}
