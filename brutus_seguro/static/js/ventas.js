/**
 * Rellena el precio unitario con el precio de catálogo al elegir producto (solo ayuda; puedes editarlo).
 */
(function () {
  const producto = document.getElementById("id_producto");
  const precio = document.getElementById("id_precio_unitario");
  if (!producto || !precio) return;

  const catalogo = {};
  try {
    const raw = document.getElementById("catalogo-precios-json");
    if (raw && raw.textContent) {
      Object.assign(catalogo, JSON.parse(raw.textContent));
    }
  } catch (_) {
    /* ignorar */
  }

  function aplicarPrecio() {
    const id = producto.value;
    if (id && catalogo[id] != null && precio.value === "") {
      precio.value = String(catalogo[id]);
    }
    if (id && catalogo[id] != null) {
      precio.placeholder = `Catalogo: $${catalogo[id]}`;
    }
  }

  producto.addEventListener("change", () => {
    const id = producto.value;
    if (id && catalogo[id] != null) {
      precio.value = String(catalogo[id]);
    }
  });
  aplicarPrecio();
})();
