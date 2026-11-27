/**
 * ÉTAT PARTAGÉ : utilisateur connecté.
 *
 * Un "Context" React rend une valeur accessible à tous les composants sans la
 * passer de parent en enfant. Ici : l'utilisateur et les actions login /
 * register / logout. N'importe quel composant y accède avec useAuth().
 *
 * La session est gardée dans le localStorage (clé "auth") pour rester
 * connecté après un rechargement de page. httpApi.js y lit le jeton.
 */
import { createContext, useContext, useState } from 'react';
import * as api from '../api/index.js';

const STORAGE_KEY = 'auth';

const AuthContext = createContext(null);

function loadSession() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY));
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  // session = { user, token } ou null si personne n'est connecté
  const [session, setSession] = useState(loadSession);

  function saveSession(newSession) {
    setSession(newSession);
    if (newSession) localStorage.setItem(STORAGE_KEY, JSON.stringify(newSession));
    else localStorage.removeItem(STORAGE_KEY);
  }

  // En cas d'échec, api.login lance une erreur : la page Login l'affiche.
  async function login(email, password) {
    const newSession = await api.login(email, password);
    saveSession(newSession);
    return newSession.user;
  }

  async function register(data) {
    const newSession = await api.register(data);
    saveSession(newSession);
    return newSession.user;
  }

  function logout() {
    saveSession(null);
  }

  const value = { user: session?.user ?? null, login, register, logout };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/** À utiliser dans un composant : const { user, login } = useAuth(); */
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth doit être utilisé dans <AuthProvider>');
  return context;
}
