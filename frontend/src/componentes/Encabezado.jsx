export default function Encabezado({ usuario }) {
  return (
    <header className="encabezado">
      <span className="encabezado__marca">El Cortijo</span>
      <span className="encabezado__usuario">{usuario}</span>
    </header>
  );
}
