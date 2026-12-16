export default function Pagina({ centrada = false, children }) {
  return <main className={`pagina ${centrada ? "pagina--centrada" : ""}`}>{children}</main>;
}
