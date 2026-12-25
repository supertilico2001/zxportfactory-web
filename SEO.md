# Caviar Series — SEO editorial y OpenSEO

## Alcance del proyecto
- Proyecto editorial: Caviar Series — revista retro bilingüe (ES/EN). El proyecto conectado de OpenSEO y la propiedad de Search Console conservan su identificación original ZX Port Factory y sus URLs.
- URL pública exacta: https://supertilico2001.github.io/zxportfactory-web/
- Sitemap: https://supertilico2001.github.io/zxportfactory-web/sitemap.xml
- Raíz de contenidos en español; `/en/` en inglés. No analizar todo el dominio github.io como si fuera nuestro.
- Los lectores son aficionados, coleccionistas, desarrolladores de homebrew y personas interesadas en preservación y nuevas conversiones. Caviar Series (Slider & Wolfman) es el estudio propio, no la totalidad del contenido editorial.
- Objetivos: descubrimiento orgánico, visitas al archivo de noticias y a contenidos por plataforma, participación en foro y visitas al catálogo propio. No se han medido volúmenes de búsqueda, posiciones, competidores por tráfico, clics ni conversiones.

## OpenSEO: conexión y medición
1. Conectar la aplicación oficial [OpenSEO para ChatGPT](https://openseo.so/docs/chatgpt) o un agente compatible (Hermes) con [MCP](https://openseo.so/docs/mcp). Los [skills públicos](https://openseo.so/docs/skills/setup) se instalan en el agente, no en la web pública. El endpoint alojado es `https://app.openseo.so/mcp`; para self-hosting consultar la documentación oficial. Autenticar dentro de la app; nunca guardar claves o tokens en el repositorio o frontend.
2. Verificar la conexión y listar proyectos; crear o reutilizar una ficha para ZX Port Factory. Si el proveedor solo acepta dominios, documentar la ruta exacta y limitar los informes de rastreo a ese prefijo; no atribuir métricas del resto del host al portal.
3. Conectar una propiedad **URL-prefix** de [Google Search Console](https://search.google.com/search-console/) para esta URL y enviar el sitemap. Se requiere verificar la propiedad en Google. El robots.txt de este proyecto reside en una subruta; solo el archivo de la raíz del host controla el rastreo, por lo que la presentación del sitemap en Search Console es especialmente importante. Propiedad verificada el 23/12/2026 y sitemap enviado; conservar la etiqueta pública de verificación del generador. OpenSEO está conectado a la propiedad exacta y Google confirmó indexación de la portada; aún no hay datos de rendimiento. No atribuir el aviso inicial sobre sitemap a un defecto del XML sin evidencia.
4. Utilizar el contexto del proyecto para una auditoría gratuita o calcular el coste antes de iniciar una auditoría de pago. Rank tracking, competidores, palabras clave, backlinks y AI visibility deben utilizar datos reales del proveedor con país e idioma. No iniciar consumo recurrente ni comprar créditos sin autorización.
5. Cada semana, revisar cobertura/indexación desde Search Console (cuando esté conectada), artículos recientes, problemas técnicos y oportunidades de contenido. Revisar a mano las recomendaciones antes de publicar o editar; no publicar contenido ni insertar palabras clave automáticamente.

## Hipótesis iniciales, no palabras clave medidas
| Español | English |
| --- | --- |
| noticias videojuegos retro | retro gaming news |
| nuevos juegos ZX Spectrum | new ZX Spectrum games |
| conversiones Commodore Amiga | Commodore Amiga game ports |
| juegos homebrew Amstrad | Amstrad homebrew games |
| lanzamientos Spectrum Next | ZX Spectrum Next releases |
| juegos arcade retro | retro arcade games |
| música chiptune IA | AI chiptune music |
| Caviar Series ZX Port Factory | Caviar Series ZX Port Factory |

Referencias editoriales a comparar, no clasificación de competidores por métricas: Indie Retro News, El Mundo del Spectrum, Retro Game Wire. Las noticias deben mantener fuentes, créditos, información verificada y traducción fiel.

## Control técnico sin coste de datos
`python3 tools/seo_audit.py` revisa títulos, descripciones, H1, URLs canónicas, hreflang, imágenes sociales, datos estructurados y sitemap/RSS. El workflow SEO technical audit registra el resultado cada vez que cambia el sitio. No sustituye a la medición de OpenSEO o Search Console, no mide clasificación ni garantiza indexación.
Los metadatos describen el contenido publicado; las fotografías de archivo se diferencian de capturas de juego. No se inventan fechas de publicación propias en NewsArticle: el campo opcional `published_at` debe registrarse explícitamente al publicar.

## Auditoría OpenSEO del 23 de diciembre de 2026

- Rastreo de 46 URL (32 canónicas y 14 filtros de noticias) sin renderizado JS ni Lighthouse, 0 créditos. La canonicalización de filtros es deliberada: conservarla.
- Se detectaron cuatro advertencias de contenido breve y once sugerencias de títulos/descripciones. Las mejoras deben aportar información, no texto de relleno; el catálogo de estudio se mantiene en `content/studio.json` con fichas oficiales de itch.io.
- Las recomendaciones de longitud son heurísticas de presentación, no factores de posicionamiento. Las páginas de podcast y TV distinguen publicaciones reales de planes.
- Las inspecciones de Search Console mostraron la portada indexada y otras siete rutas sin reconocer; volver a revisar cuando Google las descubra. No se han medido volúmenes o posiciones con datos de pago.
