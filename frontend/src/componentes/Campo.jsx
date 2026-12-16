export default function Campo({ id, etiqueta, error, ...entrada }) {
  return (
    <div className="formulario__campo">
      <label className="formulario__etiqueta" htmlFor={id}>{etiqueta}</label>
      <input
        className={`formulario__entrada ${error ? "formulario__entrada--invalida" : ""}`}
        id={id} name={id}
        aria-invalid={Boolean(error)} aria-describedby={error ? `error-${id}` : undefined}
        {...entrada}
      />
      {error && <p className="formulario__error" id={`error-${id}`}>{error}</p>}
    </div>
  );
}
