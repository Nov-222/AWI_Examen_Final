import { Link } from "react-router-dom";

// <button> por defecto; con `href` es un enlace normal y con `to` un enlace de la aplicacion.
export default function Boton({ variante = "primario", href, to, ...resto }) {
  const clase = `boton boton--${variante}`;
  if (to) return <Link className={clase} to={to} {...resto} />;
  if (href) return <a className={clase} href={href} {...resto} />;
  return <button className={clase} {...resto} />;
}
