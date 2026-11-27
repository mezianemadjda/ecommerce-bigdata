/**
 * Mise en forme commune à toute l'interface.
 * Pour changer de devise (ex. 'MAD', 'DZD'), il suffit de modifier CURRENCY.
 */
const CURRENCY = 'EUR';

const priceFormatter = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: CURRENCY });

/** 79.9 → "79,90 €" */
export function formatPrice(value) {
  return priceFormatter.format(value);
}
