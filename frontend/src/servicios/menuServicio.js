import * as menuRepositorio from "../repositorios/menuRepositorio.js";

export const INTERVALO_MS = 5000; // cada cuánto se vuelve a pedir el menú (CC-5)
export const TAMANO_PAGINA = 10;

// El carrito necesita todos los platos, no solo una página.
export async function verMenuCompleto(token) {
  const pedir = (page) => menuRepositorio.listar({ ordering: "nombre", page, page_size: 50 }, token);
  const primera = await pedir(1);
  const results = [...primera.results];
  for (let page = 2; results.length < primera.count; page++) {
    const siguiente = await pedir(page);
    if (!siguiente.results.length) break;
    results.push(...siguiente.results);
  }
  return { ...primera, results };
}

export const verMenu = ({ nombre, orden, pagina }, token) =>
  menuRepositorio.listar({ nombre, ordering: orden, page: pagina, page_size: TAMANO_PAGINA }, token);
