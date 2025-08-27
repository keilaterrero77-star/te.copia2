document.addEventListener('DOMContentLoaded', function() {
    // Función para inicializar la funcionalidad de desplazamiento para cada galería
    function initGaleria() {
        // Seleccionar todos los contenedores de galería
        const galerias = document.querySelectorAll('.galeria-container');
        
        galerias.forEach(galeria => {
            const galeriaElement = galeria.querySelector('.galeria-platillos');
            const btnLeft = galeria.querySelector('.scroll-btn.left');
            const btnRight = galeria.querySelector('.scroll-btn.right');
            
            // Ocultar botones si no hay elementos para desplazar
            if (galeriaElement.scrollWidth <= galeriaElement.clientWidth) {
                if (btnLeft) btnLeft.style.display = 'none';
                if (btnRight) btnRight.style.display = 'none';
                return;
            }
            
            // Mostrar botones solo si hay elementos para desplazar
            if (btnLeft) {
                btnLeft.style.display = 'flex';
                btnLeft.addEventListener('click', () => {
                    galeriaElement.scrollBy({
                        left: -300, // Ajusta este valor según el ancho de tus tarjetas
                        behavior: 'smooth'
                    });
                });
            }
            
            if (btnRight) {
                btnRight.style.display = 'flex';
                btnRight.addEventListener('click', () => {
                    galeriaElement.scrollBy({
                        left: 300, // Ajusta este valor según el ancho de tus tarjetas
                        behavior: 'smooth'
                    });
                });
            }
            
            // Ocultar botones al llegar a los extremos
            galeriaElement.addEventListener('scroll', () => {
                if (btnLeft) {
                    btnLeft.style.opacity = galeriaElement.scrollLeft > 10 ? '1' : '0.5';
                    btnLeft.disabled = galeriaElement.scrollLeft === 0;
                }
                
                if (btnRight) {
                    const maxScroll = galeriaElement.scrollWidth - galeriaElement.clientWidth - 10;
                    btnRight.style.opacity = galeriaElement.scrollLeft < maxScroll ? '1' : '0.5';
                    btnRight.disabled = galeriaElement.scrollLeft >= maxScroll;
                }
            });
            
            // Inicializar estado de los botones
            if (btnLeft) {
                btnLeft.style.opacity = '0.5';
                btnLeft.disabled = true;
            }
            
            if (btnRight) {
                btnRight.style.opacity = galeriaElement.scrollWidth > galeriaElement.clientWidth ? '1' : '0.5';
                btnRight.disabled = galeriaElement.scrollWidth <= galeriaElement.clientWidth;
            }
        });
        
        // Añadir efecto de carga para imágenes
        const imagenes = document.querySelectorAll('.platillo-img');
        imagenes.forEach(img => {
            // Si la imagen ya está en caché, no mostrar efecto de carga
            if (img.complete) return;
            
            // Mostrar efecto de carga
            img.classList.add('loading');
            
            // Cuando la imagen se cargue, quitar el efecto
            img.addEventListener('load', function() {
                this.classList.remove('loading');
            });
            
            // En caso de error al cargar la imagen
            img.addEventListener('error', function() {
                this.classList.remove('loading');
                this.alt = 'Imagen no disponible';
                // Opcional: puedes establecer una imagen de reemplazo
                // this.src = 'ruta/a/imagen-de-reemplazo.jpg';
            });
        });
    }
    
    // Inicializar la galería cuando el DOM esté completamente cargado
    initGaleria();
    
    // Volver a inicializar si se carga contenido dinámico
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.addedNodes.length) {
                initGaleria();
            }
        });
    });
    
    // Observar cambios en el documento
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
});
