/**
 * Bandeau de consentement au suivi (loi 18-07, RGPD).
 *  - affiché tant que le visiteur n'a pas choisi ;
 *  - « Refuser » est aussi visible que « Accepter », et le site reste utilisable ;
 *  - le choix peut être changé à tout moment avec le lien du pied de page.
 * Le blocage des événements se fait dans tracking.js, pas ici.
 */
export default function ConsentBanner({ onChoice }) {
  return (
    <section className="consent" aria-label="Consentement au suivi">
      <p>
        Avec votre accord, DataShop enregistre les produits que vous consultez, ajoutez au
        panier et achetez, pour vous proposer des recommandations. Sans votre accord, aucune
        de ces actions n'est enregistrée pour l'analyse.
      </p>
      <div className="consent-actions">
        <button type="button" className="button" onClick={() => onChoice(false)}>Refuser</button>
        <button type="button" className="button" onClick={() => onChoice(true)}>Accepter</button>
      </div>
    </section>
  );
}
