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
    // Se guarda de inmediato: si se navega justo después (al terminar la compra), la página se desmonta
    // antes de que el efecto de arriba guarde, y el carrito vaciado volvería a leerse lleno.
    vaciar: () => {
      carritoRepositorio.guardar(usuarioId, CARRITO_VACIO);
      setCarrito(CARRITO_VACIO);
    },
  };
}