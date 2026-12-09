const API = "http://127.0.0.1:8000/api/";
const login = document.querySelector("#login");
const productos = document.querySelector("#productos");
const nuevoProducto = document.querySelector("#nuevo-producto");
const lista = document.querySelector("#lista");
const listaVacia = document.querySelector("#lista-vacia");
const usuario = document.querySelector("#usuario");
const salir = document.querySelector("#salir");
const actualizar = document.querySelector("#actualizar");
const estado = document.querySelector("#estado");
const controles = [login.querySelector("fieldset"), nuevoProducto.querySelector("fieldset"), salir, actualizar];
let csrfToken;

async function pedir(ruta, { method = "GET", body } = {}) {
    const headers = { Accept: "application/json" };
    if (method !== "GET") {
        headers["X-CSRFToken"] = csrfToken;
    }
    if (typeof body === "string") {
        headers["Content-Type"] = "application/json";
    }

    const respuesta = await fetch(new URL(ruta, API), {
        method,
        headers,
        body,
        credentials: "include",
        redirect: "error",
        signal: AbortSignal.timeout(8000),
    });

    if (respuesta.status === 204) return;
    const esJson = respuesta.headers.get("Content-Type")?.startsWith("application/json");
    const datos = esJson ? await respuesta.json() : null;
    if (!respuesta.ok) {
        const detalle = typeof datos?.detail === "string" ? ` ${datos.detail}` : "";
        throw new Error(`Error HTTP ${respuesta.status}.${detalle}`);
    }
    if (!esJson) throw new Error("La API debe responder en JSON.");
    return datos;
}

function mostrarSesion(sesion) {
    if (
        typeof sesion?.csrfToken !== "string" ||
        (sesion.usuario !== null && typeof sesion.usuario !== "string")
    ) {
        throw new Error("La respuesta de sesión tiene un formato inválido.");
    }
    csrfToken = sesion.csrfToken;
    login.hidden = sesion.usuario !== null;
    productos.hidden = sesion.usuario === null;
    usuario.textContent = sesion.usuario ?? "";
    lista.replaceChildren();
    listaVacia.hidden = true;
}

async function cargarProductos() {
    const datos = await pedir("productos/");
    if (!Array.isArray(datos) || !datos.every((producto) => (
        typeof producto?.nombre === "string" && producto.nombre.length <= 100 &&
        typeof producto.precio === "string" && /^-?\d{1,8}\.\d{2}$/.test(producto.precio) &&
        Number.isSafeInteger(producto.stock) && producto.stock >= 0
    ))) {
        throw new Error("La lista de productos tiene un formato inválido.");
    }

    const filas = document.createDocumentFragment();
    for (const { nombre, precio, stock } of datos) {
        const fila = document.createElement("li");
        fila.textContent = `${nombre} · $${precio} · Stock ${stock}`;
        filas.append(fila);
    }
    lista.replaceChildren(filas);
    listaVacia.hidden = datos.length > 0;
}

async function ejecutar(accion, mensaje = "") {
    estado.textContent = "Consultando la API…";
    estado.removeAttribute("data-error");
    controles.forEach((control) => { control.disabled = true; });
    try {
        await accion();
        estado.textContent = mensaje;
    } catch (error) {
        estado.setAttribute("data-error", "");
        estado.textContent = error.name === "TimeoutError"
            ? "La API tardó más de ocho segundos en responder."
            : error.message;
    } finally {
        controles.forEach((control) => { control.disabled = false; });
    }
}

login.addEventListener("submit", (evento) => {
    evento.preventDefault();
    const body = new URLSearchParams(new FormData(login));
    ejecutar(async () => {
        // Obtiene un token vigente antes del login. Django lo rota al autenticar.
        csrfToken = (await pedir("sesion/")).csrfToken;
        const sesion = await pedir("sesion/login/", { method: "POST", body });
        login.reset();
        mostrarSesion(sesion);
        await cargarProductos();
    }, "Sesión iniciada.");
});

nuevoProducto.addEventListener("submit", (evento) => {
    evento.preventDefault();
    const campos = Object.fromEntries(new FormData(nuevoProducto));
    ejecutar(async () => {
        await pedir("productos/", { method: "POST", body: JSON.stringify(campos) });
        nuevoProducto.reset();
        await cargarProductos();
    }, "Producto guardado.");
});

salir.addEventListener("click", () => {
    ejecutar(async () => {
        await pedir("sesion/logout/", { method: "POST" });
        nuevoProducto.reset();
        mostrarSesion({ usuario: null, csrfToken });
    }, "Sesión cerrada.");
});

actualizar.addEventListener("click", () => ejecutar(cargarProductos, "Lista actualizada."));

ejecutar(async () => {
    const sesion = await pedir("sesion/");
    mostrarSesion(sesion);
    if (sesion.usuario !== null) await cargarProductos();
});
