import pdfplumber

SKILLS_FRONTEND = [
    "html", "css", "javascript", "typescript", "angular", "ionic", "bootstrap", "chart.js"
]
SKILLS_BACKEND = [
    "node.js", "firebase", "sql", "mongodb", "c#", "python",
    "postgresql", "dynamodb", "devops"
]
SKILLS_HERRAMIENTAS = [
    "git", "github", "aws", "unity", "postman", "jira",
    "docker", "bitbucket", "notion", "trello"
]
SKILLS_QA = [
    "beta tester", "qa", "tester", "reporte de bugs",
    "testing", "experiencia de usuario"
]
METODOLOGIAS = ["scrum", "kanban"]

EXPERIENCIA_LABORAL = [
    {
        "puesto": "Beta Tester",
        "empresa": "Chrono (videojuego)",
        "descripcion": (
            "Reporte de bugs y errores en fase beta de videojuego "
            "de puzzles/plataformas. Colaboración con equipo de desarrollo "
            "para mejorar la experiencia de usuario."
        ),
    }
]

PROYECTOS = [
    {
        "nombre": "Sistema Contable Integral",
        "descripcion": (
            "Sistema contable completo con automatización financiera, "
            "asientos contables con partida doble, reportes (Balance General, "
            "Estado de Resultados), dashboard ejecutivo e integración CSV."
        ),
        "tecnologias": ["python", "sql"],
    },
    {
        "nombre": "Inquiro",
        "descripcion": (
            "Web app para gestión y análisis de encuestas con Angular y MongoDB. "
            "Rutas protegidas, análisis con IA, gráficos con Chart.js, "
            "exportación CSV y consumo de API REST."
        ),
        "tecnologias": ["angular", "mongodb", "chart.js", "api rest"],
    },
    {
        "nombre": "Books",
        "descripcion": (
            "Web app de gestión de libros con Angular. Diseño de landing, "
            "colecciones personalizadas, componentes reutilizables y SCRUM."
        ),
        "tecnologias": ["angular", "scrum"],
    },
    {
        "nombre": "TuristeAR",
        "descripcion": (
            "Web app híbrida para turistas en Buenos Aires con Angular, "
            "Ionic y Firebase. Puntos de interés, agenda personalizada "
            "y autenticación de usuarios."
        ),
        "tecnologias": ["angular", "ionic", "firebase"],
    },
]

EDUCACION = [
    {
        "titulo": "Desarrollador de Software (título en trámite)",
        "institucion": "IFTS N°11",
        "periodo": "Ago 2023 – Nov 2025",
    },
    {
        "titulo": "Bachillerato",
        "institucion": "E.E.M 02 D.E 13",
        "periodo": "2017 – 2022",
    },
]

CURSOS = [
    "Desarrollo de Juegos con Unity (2021)",
    "Tester QA — Talento Tech (Ago 2025 – Nov 2025)",
]

IDIOMAS = {
    "español": "Nativo",
    "inglés": "B2 (Certificado IELTS)",
}

PERFIL_RESUMEN = (
    "Desarrollador de Software con habilidades en frontend (Angular, "
    "TypeScript, Ionic), backend (Node.js, Python, SQL, MongoDB) y "
    "experiencia en QA/testing. Manejo de metodologías ágiles (SCRUM, Kanban), "
    "inglés B2 certificado y trabajo en equipo colaborativo."
)


def leer_cv(path: str = "cv.pdf") -> dict:
    """
    Combina los datos hardcodeados con una lectura real del PDF.
    Si el PDF no está disponible, devuelve igual los datos conocidos.
    """
    texto_crudo = _extraer_texto_pdf(path)

    return {
        "nombre": "Santino Matías Sosa Paredes",
        "contacto": {
            "telefono": "+54 9 11 5762-4952",
            "email": "santinososaparedes@gmail.com",
            "linkedin": "https://www.linkedin.com/in/santino-matias-sosa-paredes-774059245/",
            "ubicacion": "Villa Lugano, Buenos Aires, Argentina",
        },
        "resumen": PERFIL_RESUMEN,
        "skills": {
            "frontend": SKILLS_FRONTEND,
            "backend": SKILLS_BACKEND,
            "herramientas": SKILLS_HERRAMIENTAS,
            "qa": SKILLS_QA,
            "metodologias": METODOLOGIAS,
        },
        "todas_las_skills": (
            SKILLS_FRONTEND + SKILLS_BACKEND +
            SKILLS_HERRAMIENTAS + SKILLS_QA + METODOLOGIAS
        ),
        "experiencia": EXPERIENCIA_LABORAL,
        "proyectos": PROYECTOS,
        "educacion": EDUCACION,
        "cursos": CURSOS,
        "idiomas": IDIOMAS,
        "texto_crudo": texto_crudo,  
    }

def _extraer_texto_pdf(path: str) -> str:
    try:
        texto = ""
        with pdfplumber.open(path) as pdf:
            for pagina in pdf.pages:
                texto += pagina.extract_text() or ""
        return texto
    except Exception:
        return ""


KEYWORDS_GENERALES = [
    "cajero", "call center", "atención al cliente", "vendedor",
    "repositor", "administrativo", "recepcionista", "operador",
]

def matchear_oferta(descripcion: str, cv: dict, titulo: str = "") -> dict:
    texto = (descripcion + " " + titulo).lower()

    # Si es un trabajo general (cajero, call center, etc.), aprobar directo
    for keyword in KEYWORDS_GENERALES:
        if keyword in texto:
            return {
                "skills_coincidentes": [keyword],
                "porcentaje_match": 100,
                "aplicar": True,
                "destacar": [],
                "tipo": "general",
            }

    # Si no hay descripción cargada, bajar el umbral y usar el título
    if not descripcion.strip():
        skills_titulo = [
            s for s in cv["todas_las_skills"]
            if s.lower() in texto
        ]
        return {
            "skills_coincidentes": skills_titulo,
            "porcentaje_match": 100 if skills_titulo else 0,
            "aplicar": bool(skills_titulo),
            "destacar": skills_titulo[:5],
            "tipo": "titulo_only",
        }

    # Match normal contra descripción completa
    skills_match = [
        s for s in cv["todas_las_skills"]
        if s.lower() in texto
    ]
    porcentaje = round(len(skills_match) / len(cv["todas_las_skills"]) * 100)

    return {
        "skills_coincidentes": skills_match,
        "porcentaje_match": porcentaje,
        "aplicar": porcentaje >= 10,  # bajamos el umbral de 20 a 10
        "destacar": skills_match[:5],
        "tipo": "normal",
    }


if __name__ == "__main__":
    cv = leer_cv("cv.pdf")
    print(f"Nombre: {cv['nombre']}")
    print(f"Skills totales: {len(cv['todas_las_skills'])}")
    print(f"Frontend: {cv['skills']['frontend']}")
    print(f"QA: {cv['skills']['qa']}")
    print()

    oferta = "Buscamos QA Tester con conocimientos en testing, jira y scrum"
    resultado = matchear_oferta(oferta, cv)
    print(f"Match con oferta de QA: {resultado['porcentaje_match']}%")
    print(f"Skills que coinciden: {resultado['skills_coincidentes']}")
    print(f"¿Aplicar?: {resultado['aplicar']}")