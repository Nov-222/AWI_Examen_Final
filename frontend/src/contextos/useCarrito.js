import { useEffect, useState } from "react";
import * as carritoRepositorio from "../repositorios/carritoRepositorio.js";
import { CARRITO_VACIO, conCantidad, contarUnidades } from "../servicios/carritoServicio.js";

export function useCarrito(usuarioId) {
  const [carrito, setCarrito] = useState(() => ({ ...CARRITO_VACIO, ...carritoRepositorio.leer(usuarioId) }));

  useEffect(() => {
    carritoRepositorio.guardar(usuarioId, carrito);
  }, [usuarioId, carrito]);

  return {
    carrito,
    unidades: contarUnidades(carrito),
    cambiarCantidad: (platoId, cantidad) => setCarrito((c) => conCantidad(c, platoId, cantidad)),
    cambiar: (campos) => setCarrito((c) => ({ ...c, ...campos })),
  };
}
