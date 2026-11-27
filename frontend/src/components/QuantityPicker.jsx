/**
 * Sélecteur de quantité − 1 +.
 * Des boutons plutôt qu'un champ libre : on évite les saisies vides ou négatives.
 */
export default function QuantityPicker({ value, onChange, min = 1, max = Infinity }) {
  return (
    <div className="qty">
      <button type="button" onClick={() => onChange(value - 1)} disabled={value <= min} aria-label="Diminuer">−</button>
      <span aria-live="polite">{value}</span>
      <button type="button" onClick={() => onChange(value + 1)} disabled={value >= max} aria-label="Augmenter">+</button>
    </div>
  );
}
