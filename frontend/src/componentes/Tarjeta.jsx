export default function Tarjeta({ titulo, texto, children }) {
  return (
    <section className="tarjeta">
      {titulo && <h1 className="tarjeta__titulo">{titulo}</h1>}
      {texto && <p className="tarjeta__texto">{texto}</p>}
      {children}
    </section>
  );
}
