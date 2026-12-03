# Motor de noticias de NPC Latino

Corre gratis en GitHub Actions cada 2 horas:

1. **Capta** las noticias de `fuentes.json` (las fuentes de Feedly + búsquedas de Google News sobre esports y RD).
2. **Agrupa** las noticias del mismo tema aunque estén en español, inglés o japonés (IA gratis de Cloudflare).
3. **Puntúa** el potencial viral: cobertura, velocidad, fuente oficial, Japón adelantado y bono NPC
   (RD y MenaRD, Latinoamérica, juegos de pelea y esports).
4. Manda las mejores a la **bandeja** (hoja de Google). Ahí se marca «Sí» en ¿Publicar?.
5. Con las marcadas para producir **redacta** con la voz de NPC y deja el **borrador en WordPress** con la foto
   original de la noticia como destacada y dentro del artículo (más el video de YouTube si lo hay). Solo se citan fuentes oficiales.
6. Cuando se aprueba en «¿Publicar?», sale a la web y recién ahí se arma la **pieza de Instagram** (1080×1350) y se programa.

## Secretos (Settings → Secrets and variables → Actions)
| Nombre | Qué es |
|---|---|
| `CF_API_TOKEN` | Token de Cloudflare con permiso Workers AI |
| `NPC_BANDEJA_URL` | URL de la aplicación web de Apps Script (`apps_script/Codigo.gs`) |
| `NPC_BANDEJA_CLAVE` | La clave puesta en `CLAVE` dentro de Codigo.gs |
| `NPC_WP_USUARIO` | Usuario de WordPress |
| `NPC_WP_CLAVE` | Contraseña de aplicación de WordPress |

Variables: `CF_ACCOUNT_ID` (cuenta de Cloudflare) y `NPC_WP_ESTADO` (`draft` por defecto; `publish` para publicar directo).

## Plantilla
`plantilla/fondo.png` (opcional): el fondo del diseño original a 1080×1350 sin foto ni titular. Si no está, el motor dibuja el fondo.
