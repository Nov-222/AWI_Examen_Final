export default function EstadoLocal({ abierto }) {
  // Antes de la primera respuesta del servidor no se muestra nada,
  // para no parpadear un "cerrado" falso.
  if (abierto === undefined || abierto === null) return null;

  return (
    <div
      className={`estado-local ${abierto ? "estado-local--abierto" : "estado-local--cerrado"}`}
      role="status"
    >
      <span className="estado-local__punto" aria-hidden="true" />
      <strong>{abierto ? "Local abierto" : "Local cerrado"}</strong>
      {!abierto && <span className="estado-local__nota">Por ahora no se pueden hacer pedidos.</span>} {/* RN-13 */}
    </div>
  );
}