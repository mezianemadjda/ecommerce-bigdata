/**
 * Connexion et inscription sur la même page, avec deux onglets.
 * Après succès, on renvoie l'utilisateur vers ?redirect=… (ex. /paiement)
 * ou vers l'accueil.
 */
import { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { API_MODE } from '../api/index.js';
import { useAuth } from '../context/AuthContext.jsx';

/** N'accepte que des chemins internes (« /paiement »), jamais un autre site. */
function safeRedirect(value) {
  return value && value.startsWith('/') && !value.startsWith('//') ? value : '/';
}

export default function Login() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const redirectTo = safeRedirect(searchParams.get('redirect'));

  const [mode, setMode] = useState('login'); // 'login' | 'register'
  const [form, setForm] = useState({ name: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const isRegister = mode === 'register';

  function handleChange(e) {
    const { name, value } = e.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  function switchMode(newMode) {
    setMode(newMode);
    setError('');
  }

  async function handleSubmit(e) {
    e.preventDefault();

    // Vérifications simples côté navigateur (le backend vérifiera aussi).
    if (isRegister && !form.name.trim()) return setError('Indiquez votre nom.');
    if (!form.email.includes('@')) return setError('Adresse email invalide.');
    if (form.password.length < 6) return setError('Le mot de passe doit faire au moins 6 caractères.');

    setError('');
    setSubmitting(true);
    try {
      if (isRegister) await register(form);
      else await login(form.email, form.password);
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err.message || 'Une erreur est survenue.');
      setSubmitting(false);
    }
  }

  return (
    <section className="auth">
      <div className="tabs" role="tablist">
        <button type="button" role="tab" aria-selected={!isRegister} className={!isRegister ? 'active' : ''} onClick={() => switchMode('login')}>
          Connexion
        </button>
        <button type="button" role="tab" aria-selected={isRegister} className={isRegister ? 'active' : ''} onClick={() => switchMode('register')}>
          Inscription
        </button>
      </div>

      <form className="form" onSubmit={handleSubmit} noValidate>
        {isRegister && (
          <label>
            Nom
            <input name="name" value={form.name} onChange={handleChange} autoComplete="name" />
          </label>
        )}
        <label>
          Email
          <input type="email" name="email" value={form.email} onChange={handleChange} autoComplete="email" />
        </label>
        <label>
          Mot de passe
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            autoComplete={isRegister ? 'new-password' : 'current-password'}
          />
        </label>

        {error && <p className="error">{error}</p>}
        <button type="submit" className="button" disabled={submitting}>
          {submitting ? 'Patientez…' : isRegister ? 'Créer mon compte' : 'Se connecter'}
        </button>

        {/* Aide affichée uniquement avec les données fictives */}
        {API_MODE === 'mock' && !isRegister && (
          <p className="muted hint">Compte de démo : demo@boutique.fr / demo123</p>
        )}
      </form>
    </section>
  );
}
