/** En-tête affiché sur toutes les pages : logo, navigation, panier, compte. */
import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import { useCart } from '../context/CartContext.jsx';

export default function Header() {
  const { user, logout } = useAuth();
  const { count } = useCart();

  return (
    <header className="header">
      <div className="container header-inner">
        <Link to="/" className="logo">DataShop</Link>

        {/* NavLink ajoute la classe "active" au lien de la page en cours */}
        <nav className="nav">
          <NavLink to="/catalogue">Catalogue</NavLink>
          <NavLink to="/panier">
            Panier {count > 0 && <span className="badge">{count}</span>}
          </NavLink>
          {user ? (
            <>
              <span className="nav-user">Bonjour, {user.name}</span>
              <button type="button" className="link-button" onClick={logout}>Déconnexion</button>
            </>
          ) : (
            <NavLink to="/connexion">Connexion</NavLink>
          )}
        </nav>
      </div>
    </header>
  );
}
