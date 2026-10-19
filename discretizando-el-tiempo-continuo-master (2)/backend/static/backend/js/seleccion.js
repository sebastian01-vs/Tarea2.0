/* ==========================================================
   Tarea 2 - Seleccion de personajes
   - cargarPersonajes(): GET a la API y dibuja las tarjetas
   - seleccionarPersonaje(): POST con el slug del personaje elegido
   URL_LISTAR y URL_SELECCIONAR vienen definidas en el template.
   ========================================================== */

const lista = document.getElementById('lista-personajes');
const mensaje = document.getElementById('mensaje');
const plantilla = document.getElementById('tpl-tarjeta');
const btnIniciar = document.getElementById('btn-iniciar');

// guardamos cual personaje esta elejido actualmente pa validar antes de inicar
let personajeSeleccionado = null;

/**
 * Lee una cookie por nombre (sacado de la doc de Django para CSRF).
 */
function getCookie(nombre) {
    const cookies = document.cookie ? document.cookie.split(';') : [];
    for (const cookie of cookies) {
        const [clave, ...valor] = cookie.trim().split('=');
        if (clave === nombre) {
            return decodeURIComponent(valor.join('='));
        }
    }
    return null;
}

/**
 * Muestra un mensaje arriba de las tarjetas.
 * tipo: '' | 'ok' | 'error'
 */
function mostrarMensaje(texto, tipo = '') {
    mensaje.textContent = texto;
    mensaje.className = 'mensaje' + (tipo ? ` mensaje--${tipo}` : '');
}

/**
 * Marca visualmente la tarjeta seleccionada, desmarca las otras
 * y habilita el boton de inicar juego.
 */
function marcarSeleccionada(slug) {
    personajeSeleccionado = slug;
    document.querySelectorAll('.tarjeta').forEach((tarjeta) => {
        const esLaElegida = tarjeta.dataset.slug === slug;
        tarjeta.classList.toggle('tarjeta--seleccionada', esLaElegida);
        tarjeta.querySelector('.tarjeta__boton').textContent = esLaElegida ? 'Seleccionado ✓' : 'Seleccionar';
    });

    // apenas elijen un personaje activamos el boton pa jugar
    if (btnIniciar) {
        btnIniciar.disabled = false;
    }
}

/**
 * Crea el elemento HTML de una tarjeta a partir de un personaje del JSON.
 */
function crearTarjeta(personaje) {
    const tarjeta = plantilla.content.firstElementChild.cloneNode(true);
    tarjeta.dataset.slug = personaje.slug;

    tarjeta.querySelector('.tarjeta__nombre').textContent = personaje.nombre;

    const img = tarjeta.querySelector('.tarjeta__imagen');
    img.src = personaje.imagen;
    img.alt = `Imagen de ${personaje.nombre}`;

    const boton = tarjeta.querySelector('.tarjeta__boton');
    boton.addEventListener('click', () => seleccionarPersonaje(personaje.slug, boton));

    return tarjeta;
}

/**
 * GET: pide todos los personajes y los renderiza.
 */
async function cargarPersonajes() {
    try {
        const respuesta = await fetch(URL_LISTAR, {
            headers: { 'Accept': 'application/json' },
        });
        if (!respuesta.ok) {
            throw new Error(`Error ${respuesta.status} al cargar personajes`);
        }

        const datos = await respuesta.json();
        lista.innerHTML = '';

        if (datos.personajes.length === 0) {
            mostrarMensaje('No hay personajes. Ejecuta: python manage.py seed_personajes', 'error');
            return;
        }

        datos.personajes.forEach((p) => lista.appendChild(crearTarjeta(p)));

        // Si ya habia uno elegido antes, lo dejamos marcado y habilitamos el boton
        const elegido = datos.personajes.find((p) => p.seleccionado);
        if (elegido) {
            marcarSeleccionada(elegido.slug);
            mostrarMensaje(`Personaje actual: ${elegido.nombre}`);
        } else {
            mostrarMensaje('Elige tu personaje');
        }
    } catch (error) {
        console.error(error);
        mostrarMensaje('No se pudieron cargar los personajes 😢', 'error');
    }
}

/**
 * POST: envia el slug del personaje elegido.
 */
async function seleccionarPersonaje(slug, boton) {
    boton.disabled = true;
    try {
        const respuesta = await fetch(URL_SELECCIONAR, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({ slug: slug }),
        });

        const datos = await respuesta.json();
        if (!respuesta.ok) {
            throw new Error(datos.error || `Error ${respuesta.status}`);
        }

        marcarSeleccionada(datos.personaje.slug);
        mostrarMensaje(`✔ ${datos.mensaje}`, 'ok');
    } catch (error) {
        console.error(error);
        mostrarMensaje(`No se pudo seleccionar: ${error.message}`, 'error');
    } finally {
        boton.disabled = false;
    }
}

/**
 * POST: llama al endpoint que lanza juego_v1.py con subprocess.Popen
 */
async function iniciarJuego() {
    // por si acaso alguien le saca el disabled desde el inspector sin elejir personaje
    if (!personajeSeleccionado) {
        alert('Primero tienes que seleccionar un personaje antes de inicar el juego!');
        mostrarMensaje('Selecciona un personaje primero', 'error');
        return;
    }

    btnIniciar.disabled = true;
    const textoOriginal = btnIniciar.textContent;
    btnIniciar.textContent = 'Abriendo juego...';

    try {
        const respuesta = await fetch(URL_INICIAR, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({ slug: personajeSeleccionado }),
        });

        const datos = await respuesta.json();
        if (!respuesta.ok) {
            throw new Error(datos.error || `Error ${respuesta.status}`);
        }

        mostrarMensaje(`🎮 ${datos.mensaje} (revisa la ventana del juego)`, 'ok');
    } catch (error) {
        console.error(error);
        mostrarMensaje(`No se pudo inicar el juego: ${error.message}`, 'error');
    } finally {
        btnIniciar.textContent = textoOriginal;
        btnIniciar.disabled = false;
    }
}

// Al cargar la pagina pedimos los personajes y conectamos el boton de inicar
document.addEventListener('DOMContentLoaded', () => {
    cargarPersonajes();
    if (btnIniciar) {
        btnIniciar.addEventListener('click', iniciarJuego);
    }
});
