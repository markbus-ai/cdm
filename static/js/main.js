// ============================================
// GESTIÓN DE PROYECTOS Y MODAL
// ============================================

// Datos de proyectos (puedes agregar más proyectos aquí)
const projectsData = {
    mozoplus: {
        title: 'MozoPlus',
        description: 'Sistema integral de gestión para restaurantes que optimiza el servicio y mejora la experiencia del cliente. Incluye gestión de mesas, pedidos, mozos y menú digital.',
        images: [
            { src: 'img/TAB_mesas.png', alt: 'MozoPlus - Vista de Mesas' },
            { src: 'img/TAB_mozos.png', alt: 'MozoPlus - Gestión de Mozos' },
            { src: 'img/TAB_menu.png', alt: 'MozoPlus - Menú Digital' }
        ],
        technologies: ['Python', 'MySql', 'PyQt', 'Html', 'Css', 'Js'],
        features: [
            'Gestión de mesas en tiempo real',
            'Sistema de pedidos eficiente',
            'Administración de mozos y mesas',
            'Menú digital interactivo',
            'Reportes y estadísticas',
            'Interfaz intuitiva y fácil de usar'
        ]
    },
    amigorena: {
        title: 'Bot WhatsApp Amigorena',
        description: 'Bot de WhatsApp inteligente para bicicletería Amigorena. Sistema automatizado de atención al cliente con alta precisión en respuestas, procesando miles de consultas mensuales.',
        images: [
            { src: 'img/whatsapp-bot.png', alt: 'Bot WhatsApp Amigorena' }
        ],
        technologies: ['Python', 'WhatsApp API', 'IA', 'Automatización'],
        features: [
            'Más de 3 meses activo',
            '3000+ mensajes procesados',
            '93% de precisión en respuestas',
            'Atención automatizada 24/7',
            'Integración con sistema de inventario',
            'Respuestas personalizadas'
        ]
    },
    whatsplay: {
        title: 'whatsplay',
        description: 'Biblioteca open-source de scraping de WhatsApp. Herramienta potente y flexible para extraer información de conversaciones de WhatsApp de manera programática.',
        images: [
            { src: 'img/whatsplay.png', alt: 'whatsplay Library' }
        ],
technologies: [
    'Python',
    'Playwright',
    'Web Automation',
    'Web Scraping',
    'Open Source'
],
features: [
    'Código abierto en GitHub (licencia Apache 2.0)',
    'Automatización completa de WhatsApp Web',
    'Extracción de mensajes, chats y metadatos',
    'Sistema de eventos asíncronos (on_start, on_auth, on_message, etc)',
    'Persistencia de sesión (sin escanear QR cada vez)',
    'Envío y recepción de mensajes y archivos',
    'Apertura de chats por nombre o número',
    'Integración directa y simple con proyectos Python',
    'Soporte para ejecución headless en servidores',
    'Arquitectura modular y extensible',
    'Documentación clara y orientada a uso real',
    'Proyecto open source con comunidad activa'
]
},

    appiar: {
        title: 'Appi.ar',
        description: 'Soporte y mantenimiento para Appi.ar, una aplicación galardonada con premios nacionales e internacionales. Desarrollo continuo y asistencia técnica para Beemore.',
        images: [
            { src: 'img/appiar.png', alt: 'Appi.ar App' },
            { src: 'img/banner_beemore.webp', alt: 'Appi.ar App' },
            { src: 'img/appiar2.jpeg', alt: 'Appi.ar App' },
            { src: 'img/appiar3.jpeg', alt: 'Appi.ar App' }
        ],
        technologies: ['flutter', 'Web Development', 'Mantenimiento', 'Soporte', 'Firebase', 'Dart'],
        features: [
            'Premios nacionales e internacionales',
            'Soporte técnico continuo',
            'Desarrollo de nuevas funcionalidades',
            'Mantenimiento y actualizaciones',
            'Colaboración con Equalitas',
            'Optimización de rendimiento'
        ]
    }
};

let currentModalImageIndex = 0;
let currentProject = null;

// Abrir modal de proyecto
function openProjectModal(projectId) {
    currentProject = projectsData[projectId];
    if (!currentProject) return;

    const modal = document.getElementById('projectModal');
    const modalContent = document.getElementById('modalContent');

    // Construir el contenido del modal
    let imagesHTML = '';
    currentProject.images.forEach((img, index) => {
        imagesHTML += `
            <img src="${getStaticUrl(img.src)}"
                 alt="${img.alt}"
                 class="${index === 0 ? 'active' : ''}" />
        `;
    });

    let indicatorsHTML = '';
    currentProject.images.forEach((img, index) => {
        indicatorsHTML += `
            <span class="dot ${index === 0 ? 'active' : ''}"
                  onclick="goToSlide(${index})"></span>
        `;
    });

    let featuresHTML = '';
    currentProject.features.forEach(feature => {
        featuresHTML += `<li>${feature}</li>`;
    });

    let tagsHTML = '';
    currentProject.technologies.forEach(tech => {
        tagsHTML += `<span>${tech}</span>`;
    });

    modalContent.innerHTML = `
        <div class="modal-project-header">
            <h2>${currentProject.title}</h2>
            <p>${currentProject.description}</p>
            <div class="project-tags">
                ${tagsHTML}
            </div>
        </div>

<div class="modal-carousel">
  ${imagesHTML}

  <div class="modal-carousel-controls">
    <button class="prev" onclick="changeModalImage(-1)" aria-label="Imagen anterior">
      <i class="fas fa-chevron-left"></i>
    </button>

    <button class="next" onclick="changeModalImage(1)" aria-label="Siguiente imagen">
      <i class="fas fa-chevron-right"></i>
    </button>
  </div>
</div>

        <div class="carousel-indicators">
            ${indicatorsHTML}
        </div>

        <div class="modal-project-details">
            <h3>Características Principales</h3>
            <ul>
                ${featuresHTML}
            </ul>
        </div>
    `;

    currentModalImageIndex = 0;
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
}

// Cerrar modal de proyecto
function closeProjectModal() {
    const modal = document.getElementById('projectModal');
    modal.classList.remove('active');
    document.body.style.overflow = 'auto';
    currentProject = null;
}

// Cambiar imagen en el carrusel del modal
function changeModalImage(direction) {
    if (!currentProject) return;

    const images = document.querySelectorAll('.modal-carousel img');
    const dots = document.querySelectorAll('.carousel-indicators .dot');

    images[currentModalImageIndex].classList.remove('active');
    dots[currentModalImageIndex].classList.remove('active');

    currentModalImageIndex = (currentModalImageIndex + direction + images.length) % images.length;

    images[currentModalImageIndex].classList.add('active');
    dots[currentModalImageIndex].classList.add('active');
}

// Ir a un slide específico
function goToSlide(index) {
    if (!currentProject) return;

    const images = document.querySelectorAll('.modal-carousel img');
    const dots = document.querySelectorAll('.carousel-indicators .dot');

    images[currentModalImageIndex].classList.remove('active');
    dots[currentModalImageIndex].classList.remove('active');

    currentModalImageIndex = index;

    images[currentModalImageIndex].classList.add('active');
    dots[currentModalImageIndex].classList.add('active');
}

// Cerrar modal al hacer click fuera del contenido
document.addEventListener('click', function(e) {
    const modal = document.getElementById('projectModal');
    if (e.target === modal) {
        closeProjectModal();
    }
});

// Cerrar modal con tecla ESC
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeProjectModal();
    }
});

// Navegar en el carrusel con teclado
document.addEventListener('keydown', function(e) {
    const modal = document.getElementById('projectModal');
    if (modal.classList.contains('active')) {
        if (e.key === 'ArrowLeft') {
            changeModalImage(-1);
        } else if (e.key === 'ArrowRight') {
            changeModalImage(1);
        }
    }
});

// Función auxiliar para obtener URL estática (Flask)
function getStaticUrl(filename) {
    return `/static/${filename}`;
}

document.addEventListener('DOMContentLoaded', function() {
    const menuToggle = document.querySelector('.menu-toggle');
    const navLinks = document.querySelector('.nav-links');
    
    menuToggle.addEventListener('click', function() {
        navLinks.style.display = navLinks.style.display === 'flex' ? 'none' : 'flex';
    });

    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                const headerOffset = 100;
                const elementPosition = targetElement.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

                window.scrollTo({
                    top: offsetPosition,
                    behavior: 'smooth'
                });
            }

            if (window.innerWidth <= 768) {
                navLinks.style.display = 'none';
            }
        });
    });

    const style = document.createElement('style');
    style.textContent = `
        @media (max-width: 768px) {
            .nav-links.active {
                display: flex !important;
                flex-direction: column;
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                padding: 1rem;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }
            
            .nav-links a {
                margin: 0.5rem 0;
                padding: 0.5rem;
                text-align: center;
            }
        }
    `;
    document.head.appendChild(style);

    // Manejo del formulario de contacto
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', handleSubmit);
    }
});

const scrollButton = document.createElement('button');
scrollButton.className = 'scroll-top';
scrollButton.innerHTML = '<i class="fas fa-arrow-up"></i>';
document.body.appendChild(scrollButton);

window.addEventListener('scroll', () => {
    if (window.scrollY > 500) {
        scrollButton.classList.add('visible');
    } else {
        scrollButton.classList.remove('visible');
    }
});

scrollButton.addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
});

// Función para manejar el envío del formulario
async function handleSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const submitBtn = form.querySelector('.submit-btn');
    const statusDiv = document.getElementById('formStatus');
    
    // Deshabilitar el botón mientras se envía
    submitBtn.disabled = true;
    submitBtn.textContent = 'Enviando...';
    statusDiv.textContent = '';
    statusDiv.className = 'form-status';

    // Recoger los datos del formulario
    const formData = new FormData(form);

    try {
        const response = await fetch('/api/contacto', {
            method: 'POST',
            body: formData
        });


        const data = await response.json();

        if (data.success) {
            // Éxito
            statusDiv.className = 'form-status success';
            statusDiv.textContent = data.message;
            form.reset();
        } else {
            // Error
            statusDiv.className = 'form-status error';
            statusDiv.textContent = data.message;
        }
    } catch (error) {
        statusDiv.className = 'form-status error';
        statusDiv.textContent = 'Hubo un error al enviar el mensaje. Por favor, intenta nuevamente.';
        console.error('Error:', error);
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Enviar Mensaje';
        
        // Remover el mensaje después de 8 segundos
        setTimeout(() => {
            statusDiv.style.opacity = '0';
            setTimeout(() => {
                statusDiv.textContent = '';
                statusDiv.className = 'form-status';
                statusDiv.style.opacity = '1';
            }, 300);
        }, 8000);
    }

    return false;
}
