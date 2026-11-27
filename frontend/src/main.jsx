/**
 * Point d'entrée : React affiche <App /> dans la div #root de index.html.
 *  - StrictMode : vérifications supplémentaires en développement uniquement
 *    (par exemple, les effets sont lancés deux fois pour repérer les bugs).
 *  - BrowserRouter : active la navigation entre pages sans recharger le site.
 */
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App.jsx';
import './styles.css';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
