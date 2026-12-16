// Botones para quitar y agregar unidades.
export default function Cantidad({ nombre, valor, puedeSumar, alCambiar }) {
  return (
    <div className="cantidad">
      <button type="button" className="cantidad__boton" aria-label={`Quitar ${nombre}`}
        disabled={valor <= 0} onClick={() => alCambiar(valor - 1)}>−</button>
      <span className="cantidad__valor" aria-live="polite">{valor}</span>
      <button type="button" className="cantidad__boton" aria-label={`Agregar ${nombre}`}
        disabled={!puedeSumar} onClick={() => alCambiar(valor + 1)}>+</button>
    </div>
  );
}
