const searchInput = document.getElementById("buscar-producto");
const categorySelect = document.getElementById("filtro-categoria");
const container = document.getElementById("productos-container");

function renderProducts(productos) {
  if (!container) return;
  if (!productos.length) {
    container.innerHTML = `
      <article class="card item">
        <h4>No hay resultados</h4>
        <p>Intenta otro filtro o agrega nuevos productos desde gestion.</p>
      </article>
    `;
    return;
  }

  container.innerHTML = productos
    .map(
      (producto) => `
      <article class="card item">
        ${producto.imagen_url ? `<img src="${producto.imagen_url}" alt="${producto.nombre}" class="product-image">` : ""}
        <h4>${producto.nombre}</h4>
        <p>${producto.descripcion}</p>
        <p class="category">${producto.categoria}</p>
        <span class="price">$${producto.precio}</span>
      </article>
    `
    )
    .join("");
}

async function fetchProducts() {
  if (!searchInput || !categorySelect) return;
  const query = encodeURIComponent(searchInput.value.trim());
  const categoria = encodeURIComponent(categorySelect.value);
  const response = await fetch(`/api/productos/?q=${query}&categoria=${categoria}`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    if (container) {
      container.innerHTML =
        '<article class="card item"><h4>Sin datos</h4><p>No se pudo cargar el menu. Recarga la pagina.</p></article>';
    }
    return;
  }
  const data = await response.json();
  renderProducts(data.productos || []);
}

function debounce(fn, ms) {
  let t;
  return function (...args) {
    clearTimeout(t);
    t = setTimeout(() => fn.apply(this, args), ms);
  };
}

if (searchInput && categorySelect && container) {
  searchInput.addEventListener("input", debounce(fetchProducts, 320));
  categorySelect.addEventListener("change", fetchProducts);
}

const productForm = document.getElementById("producto-form");
if (productForm) {
  productForm.addEventListener("submit", (event) => {
    const nameField = document.getElementById("id_nombre");
    const priceField = document.getElementById("id_precio");
    let error = "";

    if (nameField && nameField.value.trim().length < 3) {
      error = "El nombre debe tener al menos 3 caracteres.";
    }

    if (!error && priceField && Number(priceField.value) <= 0) {
      error = "El precio debe ser mayor a 0.";
    }

    if (error) {
      event.preventDefault();
      alert(error);
    }
  });
}

const imageInput = document.getElementById("id_imagen_url");
const imagePreview = document.getElementById("preview-link");

function updatePreview() {
  if (!imageInput || !imagePreview) return;
  imagePreview.src = imageInput.value || "";
  imagePreview.style.display = imageInput.value ? "block" : "none";
}

if (imageInput && imagePreview) {
  imageInput.addEventListener("input", updatePreview);
  updatePreview();
}
