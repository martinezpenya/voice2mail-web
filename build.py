#!/usr/bin/env python3
"""Genera la web estática de Voice2Mail en docs/ (lo que sirve GitHub Pages).

Uso: python3 build.py

Los textos de los tres idiomas están en TEXTS; la estructura, en las
funciones page_*. Todo lo que hay en docs/ se regenera: no se edita a mano.
Las capturas (src/img/pantalla_*.webp) salen de capturas.py.
"""

import hashlib
import json
import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
DOMAIN = "voice2mail.martinezpenya.es"
BASE_URL = f"https://{DOMAIN}"
EMAIL = "contacto@martinezpenya.es"
AUTHOR_SITE = "https://martinezpenya.es"
IDEA_SITE = "https://jminformatica.es"
COFFEE = "https://buymeacoffee.com/martinezpenya"
REPO = "martinezpenya/voice2mail-web"
# El APK se publica en Releases de este repo; «latest» apunta siempre a la última versión.
APK_URL = f"https://github.com/{REPO}/releases/latest/download/voice2mail.apk"

# Última versión publicada. La app (variante web) lee docs/version.json para avisar de
# versiones nuevas y comprueba la SHA-256 del APK antes de instalarlo.
# Al publicar una versión: crear la release vX.Y.Z con voice2mail.apk y actualizar esto.
# None = aún no hay ninguna release: no se genera version.json.
RELEASE = {
    "version": "0.7.2",
    "build": 14,
    "sha256": "4c9a83624236dea019fd7a8ac36a14fa6082fe450c7bcbfefd33551fe80cf0d2",
    "size": 39237073,
    "notes": {
        "es": "La app te pide permiso antes de enviar tu voz a un servicio de internet: ábrela y acéptalo una vez para seguir grabando. Modelos nuevos en OpenRouter.",
        "ca": "L'app et demana permís abans d'enviar la teua veu a un servei d'internet: obri-la i accepta-ho una vegada per a continuar gravant. Models nous en OpenRouter.",
        "en": "The app asks for your permission before sending your voice to an online service: open it and agree once to keep recording. New models in OpenRouter.",
    },
}
YEAR = 2026

CSS_VERSION = hashlib.sha256((ROOT / "src/style.css").read_bytes()).hexdigest()[:10]

LANGS = ["es", "ca", "en"]
SLUGS = {
    "home": {"es": "", "ca": "ca/", "en": "en/"},
    "guide": {"es": "guia/", "ca": "ca/guia/", "en": "en/guide/"},
    "privacy": {"es": "privacidad/", "ca": "ca/privacitat/", "en": "en/privacy/"},
}

# --------------------------------------------------------------------- textos

TEXTS = {
    "es": {
        "nav_how": "Cómo funciona",
        "nav_guide": "Guía de uso",
        "nav_privacy": "Privacidad",
        "menu": "Abrir menú",
        "footer_home": "Inicio",
        "home_title": "Voice2Mail · Habla y te llega por correo",
        "home_desc": "App gratuita para Android: toca el botón, habla y la nota te llega como texto a tu correo. Transcripción en el móvil, sin cuentas ni servidores.",
        "hero_kicker": "App gratuita para Android",
        "hero_h1": "Habla y te llega por correo",
        "hero_lead": "Toca el botón, di lo que no quieres olvidar y Voice2Mail lo pasa a texto y lo envía a tu correo, o al de quien tú elijas. Sin cuentas y, si quieres, sin que el audio salga del móvil.",
        "dl_btn": "Descargar APK",
        "dl_small": "Android 8.0 o posterior",
        "guide_btn": "Cómo se usa",
        "hero_shot_alt": "Pantalla principal de Voice2Mail: botón del micrófono, aviso «Enviada a juan@ejemplo.com» y la lista de las últimas notas",
        "dl_kicker": "Descarga",
        "dl_h2": "Instálala en tu móvil",
        "dl_steps": [
            "Descarga el archivo desde el móvil en el que la vas a usar.",
            "Si Android te lo pide, permite que el navegador instale aplicaciones de origen desconocido.",
            "Si Play Protect avisa de que la app es desconocida, pulsa «Más detalles» y después «Instalar de todos modos».",
            "Abre la app: un asistente te guía en cuatro pasos.",
        ],
        "dl_note": "La app avisa cuando hay una versión nueva y la instala desde «Acerca de», sin perder tus notas ni tus ajustes.",
        "how_kicker": "Cómo funciona",
        "how_h2": "Configúrala una vez y olvídate",
        "steps": [
            ("Elige cómo y a dónde", "Un asistente te pide el permiso del micrófono, cómo pasar la voz a texto y tu cuenta de correo."),
            ("Toca y habla", "Un toque empieza a grabar y otro la envía. Si lo prefieres, mantén pulsado y suelta al acabar."),
            ("Te llega por correo", "En unos segundos tienes la nota como texto en tu bandeja, lista para copiar, reenviar o archivar."),
        ],
        "step_alts": [
            "Asistente de bienvenida con el botón «Permitir el micrófono»",
            "Grabación en curso con el botón rojo de parar, «Toca el botón para enviar» y «Cancelar»",
        ],
        "mail_from": "Voice2Mail",
        "mail_subject": "Nota de voz 19/12/2026 9:41",
        "mail_body": "Llamar a la gestoría para lo del IVA del trimestre y pedir cita para el martes.",
        "mail_footer": "Nota de voz del 19/12/2026 9:41 · 0:12 · transcrita en el móvil · Enviado con Voice2Mail",
        "features_h2": "Pensada para apuntar cosas sin pararte",
        "features": [
            ("mic", "Un toque y a hablar", "Toca para grabar y otra vez para enviar, o mantén pulsado. Para cancelar, desliza el dedo fuera del botón."),
            ("phone", "Transcripción en el móvil", "Whisper funciona dentro del teléfono: gratis, privado y sin conexión."),
            ("cloud", "O con un servicio en internet", "Con tu propia clave de OpenAI, Groq o OpenRouter: más rápido y preciso, por céntimos la hora."),
            ("mail", "Tu correo, tus destinatarios", "Envía con tu cuenta (Gmail, Outlook u otra) a una o varias direcciones, con el asunto que quieras."),
            ("retry", "Sin cobertura, sin problema", "Si no hay red, la nota espera y se envía sola en cuanto vuelve la conexión."),
            ("translate", "Castellano, valenciano e inglés", "La app y la transcripción, en los tres idiomas. Con tema claro y oscuro."),
        ],
        "engine_kicker": "Transcripción",
        "engine_h2": "Tú eliges dónde se pasa la voz a texto",
        "engine_p": "Puedes cambiarlo cuando quieras en Configuración → Transcripción.",
        "engines": [
            ("phone", "En el móvil", ["Gratis y privado: el audio no sale del teléfono", "Funciona sin conexión", "Descarga única del modelo de voz, con Wi-Fi si quieres", "Tarda algo más que la duración del audio"]),
            ("cloud", "Con un servicio en internet", ["Más rápido y acierta más palabras", "Necesita conexión", "Con tu clave de OpenAI, Groq u OpenRouter (la creas tú)", "Coste por uso: céntimos por hora de audio"]),
        ],
        "engine_shot_alt": "Ajustes de transcripción con «En el móvil» elegido, el modelo Preciso descargándose y el idioma de la voz",
        "priv_kicker": "Privacidad",
        "priv_h2": "Tú decides por dónde pasan tus notas",
        "priv_p": "Voice2Mail no tiene cuentas ni servidores propios. Las notas se guardan en tu móvil y se envían con tu cuenta de correo. Solo si eliges transcribir por internet, la voz se envía también al servicio que tú indiques.",
        "priv_link": "Lee la política de privacidad",
        "priv_checks": [
            ("lock", "Sin cuentas, sin analíticas y sin anuncios"),
            ("phone", "Con el motor del móvil, el audio no sale del teléfono"),
            ("shield", "Contraseñas y claves guardadas cifradas en el móvil"),
        ],
        "thanks_kicker": "Agradecimientos",
        "thanks_h2": "Una idea de Jordi Martínez Espí",
        "thanks_p": "Voice2Mail nació de una idea de Jordi, de JM Informática. Es gratuita y sin anuncios: si te es útil, puedes invitarme a un café.",
        "thanks_btn": "Invítame a un café",
        # Guía
        "guide_title": "Guía de uso · Voice2Mail",
        "guide_desc": "Cómo configurar Voice2Mail: cuenta de correo, contraseña de aplicación de Gmail, transcripción en el móvil o por internet, grabar y enviar notas.",
        "guide_h1": "Guía de uso",
        "guide_lead": "Todo lo que necesitas para configurar Voice2Mail y sacarle partido.",
        "toc": "En esta página",
        "guide": [
            ("primeros-pasos", "Primeros pasos", "asistente", [
                "La primera vez que abres la app, un asistente te guía en cuatro pasos:",
                ["<strong>Micrófono:</strong> pulsa «Permitir el micrófono». Sin este permiso no se puede grabar.",
                 "<strong>Transcripción:</strong> elige si la voz se pasa a texto en el móvil o con un servicio en internet (más abajo te explicamos cuál conviene).",
                 "<strong>Correo:</strong> tu cuenta para enviar y las direcciones que recibirán las notas.",
                 "<strong>¡Listo!</strong> Si elegiste el móvil, el modelo de voz se descarga entonces. Puedes grabar mientras tanto: las notas se transcriben al terminar."],
                "Todo se puede cambiar después desde Configuración (el icono de los controles, arriba a la derecha).",
            ]),
            ("correo", "Cuenta de correo", "correo", [
                "Voice2Mail envía las notas con tu propia cuenta (SMTP). Elige Gmail, Outlook u «Otro» y rellena tu dirección y la contraseña.",
                "<strong>Gmail</strong> no acepta tu contraseña normal. Necesitas una <em>contraseña de aplicación</em>:",
                ["Activa la verificación en dos pasos en tu cuenta de Google, si no la tienes.",
                 "Abre <a href=\"https://myaccount.google.com/apppasswords\">myaccount.google.com/apppasswords</a> (en la app, el enlace «Crear la contraseña de aplicación»).",
                 "Escribe un nombre, por ejemplo «Voice2Mail», y pulsa Crear.",
                 "Copia las 16 letras y pégalas en la app. No hace falta respetar los espacios."],
                "<strong>Outlook y Microsoft 365:</strong> Microsoft está retirando el envío con usuario y contraseña. Si falla, usa Gmail u otra cuenta.",
                "<strong>Otro proveedor:</strong> escribe el servidor SMTP, el puerto y la seguridad que indique tu proveedor (normalmente puerto 465 con SSL o 587 con STARTTLS).",
                "En «Enviar las notas a» puedes poner una o varias direcciones separadas por comas. Pulsa <strong>«Enviar correo de prueba»</strong> para comprobar que todo funciona.",
            ]),
            ("transcripcion", "Transcripción", "movil", [
                "<strong>En el móvil.</strong> Usa Whisper dentro del teléfono: es gratis, privado y funciona sin conexión. Antes de descargar el modelo, la app te pregunta y te deja esperar a tener Wi-Fi. Hay tres modelos:",
                [("Rápido · 162 MB", "unas cuatro veces más rápido, pero comete bastantes más errores."),
                 ("Preciso · 377 MB", "muy buena calidad en castellano; en valenciano confunde algunas palabras. Recomendado."),
                 ("Máxima calidad · 1 GB", "el que mejor entiende el valenciano. Necesita un móvil con 6 GB de RAM o más.")],
                "<strong>Con un servicio en internet.</strong> El audio se envía a OpenAI, Groq u OpenRouter con una clave tuya. Con OpenRouter eliges el modelo: GPT Transcribe o Whisper large v3 turbo. Es más rápido y acierta más, y cuesta céntimos por hora de audio. Crea la clave en <a href=\"https://platform.openai.com/api-keys\">platform.openai.com</a>, <a href=\"https://console.groq.com/keys\">console.groq.com</a> o <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, pégala en la app y pulsa «Probar la clave».",
                "<strong>Idioma de la voz.</strong> «El de la app» usa el idioma en el que tienes la app; «Automático» lo detecta en cada nota. Si hablas en valenciano, elige <strong>Valencià</strong>: el modelo escribe a veces formas del catalán central y la app las cambia por las valencianas (<em>aquest → este</em>, <em>avui → hui</em>).",
            ]),
            ("openrouter", "Elegir el modelo en OpenRouter", "openrouter", [
                "Con OpenRouter eliges <strong>gpt-transcribe</strong> (más preciso) o <strong>whisper-large-v3-turbo</strong> (más barato), y la app guarda en cada nota el modelo que la transcribió. Crea tu clave en <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, pégala en la app y pulsa «Probar la clave».",
            ]),
            ("grabar", "Grabar una nota", "grabando", [
                ["<strong>Toca</strong> el botón: empieza a grabar y no hace falta mantenerlo. Vuelve a tocarlo para enviar, o pulsa «Cancelar».",
                 "<strong>Mantén pulsado</strong> mientras hablas y suelta para enviar. Para cancelar, desliza el dedo fuera del botón antes de soltar.",
                 "Mientras grabas ves el tiempo y el nivel de la voz. Si quieres, el móvil vibra al empezar y al acabar (Configuración → Vibrar al grabar)."],
                "Debajo del botón ves a quién se enviará la nota y, al terminar, el aviso «Enviada a…».",
            ]),
            ("notas", "Tus notas", "seleccion", [
                "En «Últimas notas» ves cada nota con su estado: transcribiendo, enviada, sin red o con error. Tócala para ver el texto completo.",
                ["<strong>Sin red:</strong> no hay que hacer nada. La app lo vuelve a intentar sola cuando vuelve la conexión.",
                 "<strong>Error:</strong> la nota explica qué ha pasado (por ejemplo, una contraseña incorrecta) y tiene un botón para reintentar o revisar la configuración.",
                 "Desde una nota puedes copiar el texto, compartirlo con otra app, reenviarla o borrarla.",
                 "<strong>Borrar varias a la vez:</strong> mantén pulsada una nota para empezar a seleccionar, toca las demás que quieras (o «Seleccionar todas», arriba) y pulsa la papelera. Se borran también sus grabaciones; los correos ya enviados no cambian. Para salir sin borrar, pulsa la ✕ o atrás."],
                "Con <strong>«Revisar antes de enviar»</strong> la app te enseña el texto antes de mandarlo para que lo corrijas.",
            ]),
            ("ajustes", "Otros ajustes", "configuracion", [
                ["<strong>Asunto:</strong> puedes usar variables: {fecha}, {hora}, {duracion}, {inicio} (las primeras palabras de la nota), {resumen} (un resumen de la nota con IA, o las primeras palabras si no lo activas), {modelo} (p. ej. gpt-transcribe) y {motor} (proveedor y modelo, p. ej. OpenRouter · gpt-transcribe). En «Palabras del inicio» eliges entre 3 y 15 palabras. El resumen con IA busca las palabras importantes (qué, quién y cuándo) y evita conectores y artículos. El resumen con IA solo está disponible con transcripción por internet; usa un modelo barato de tu mismo proveedor y tu misma clave.",
                 "<strong>Adjuntar el audio:</strong> el correo lleva también la grabación.",
                 "<strong>Conservar el audio:</strong> cuántos días se guarda la grabación en el móvil después de enviarla.",
                 "<strong>Idioma y tema:</strong> castellano, valenciano o inglés; claro, oscuro o según el sistema."],
            ]),
            ("actualizaciones", "Actualizaciones", None, [
                "La app comprueba cada 12 horas si hay una versión nueva y te avisa. También puedes buscarla en «Acerca de» (el icono <em>i</em> de la pantalla principal). La descarga se comprueba antes de instalarla.",
            ]),
            ("problemas", "Si algo falla", None, [
                [("No llega el correo", "Mira en la carpeta de spam y usa «Enviar correo de prueba». En Gmail, comprueba que usas la contraseña de aplicación y no la tuya."),
                 ("Se equivoca en algunas palabras", "Elige el idioma de la voz en lugar de «Automático». Si hablas en valenciano, prueba el modelo «Máxima calidad» o el servicio por internet."),
                 ("Tarda mucho en transcribir", "En el móvil, una nota tarda un poco más de lo que dura. El modelo «Rápido» o el servicio por internet van más deprisa."),
                 ("Sin permiso para el micrófono", "Actívalo en los ajustes de Android → Aplicaciones → Voice2Mail → Permisos.")],
                "¿Otra duda? Escríbeme a {mail}.",
            ]),
        ],
        # Privacidad
        "privacy_title": "Política de privacidad · Voice2Mail",
        "privacy_desc": "Política de privacidad de Voice2Mail: sin cuentas ni servidores propios; las notas se guardan en tu móvil y se envían con tu correo.",
        "privacy_h1": "Política de privacidad",
        "updated": "Última actualización: 22 de diciembre de 2026",
        "summary": "<strong>En resumen:</strong> Voice2Mail no tiene cuentas ni servidores propios y no recoge datos para su autor. Tus notas se guardan en tu móvil y se envían con tu cuenta de correo a las direcciones que elijas. La voz solo se envía a un servicio de transcripción si tú lo eliges y lo aceptas.",
        "legal": [
            ("responsable", "Responsable", [
                "David Martínez Peña, desarrollador de la app. Contacto: {mail}.",
            ]),
            ("datos", "Datos que guarda la app", [
                "Las notas (texto, fecha y duración), las grabaciones y los ajustes se guardan en el almacenamiento interno del móvil. Las grabaciones se borran al enviar la nota o pasados los días que elijas en «Conservar el audio».",
                "La contraseña del correo y la clave de API se guardan cifradas con el almacén de claves de Android.",
                "Si tienes activada la copia de seguridad de Android, el sistema puede incluir las notas y los ajustes en la copia de tu cuenta de Google, según la configuración de tu teléfono.",
            ]),
            ("transcripcion", "Transcripción", [
                "<strong>En el móvil:</strong> el audio se procesa dentro del teléfono y no se envía a ningún sitio. El modelo de voz se descarga una vez desde Hugging Face (huggingface.co), que recibe la dirección IP del móvil.",
                "<strong>Con un servicio en internet:</strong> el audio de cada nota se envía a OpenAI, Groq u OpenRouter, según elijas, con tu propia clave. La app te pide permiso antes. OpenRouter lo reenvía a la empresa que ejecuta el modelo. Si activas el resumen con IA, el texto transcrito también se envía a ese mismo proveedor. El tratamiento lo rigen sus políticas: <a href=\"https://openai.com/policies/privacy-policy/\">OpenAI</a>, <a href=\"https://groq.com/privacy-policy/\">Groq</a> y <a href=\"https://openrouter.ai/privacy\">OpenRouter</a>.",
            ]),
            ("correo", "Envío por correo", [
                "Las notas se envían desde tu cuenta de correo, a través del servidor SMTP que configuras, a las direcciones que tú eliges. Si activas «Adjuntar el audio», el correo lleva también la grabación. El tratamiento en tu proveedor de correo lo rige su propia política.",
            ]),
            ("actualizaciones", "Actualizaciones", [
                "Solo en la versión que se descarga de esta web (en Google Play las actualizaciones las gestiona la tienda): la app descarga como mucho cada 12 horas un archivo público ({domain}/version.json) para saber si hay una versión nueva, y el APK desde GitHub si decides instalarla. Estas peticiones no incluyen ningún dato tuyo; como en cualquier conexión, el servidor recibe la dirección IP.",
            ]),
            ("permisos", "Permisos", [
                ["<strong>Micrófono:</strong> para grabar las notas, solo mientras grabas.",
                 "<strong>Internet y estado de la red:</strong> para enviar los correos, transcribir por internet, descargar el modelo y saber si hay Wi-Fi.",
                 "<strong>Instalar aplicaciones:</strong> solo en la versión de esta web, para instalar las actualizaciones de la propia app.",
                 "<strong>Notificaciones y servicio en primer plano:</strong> para mostrar el progreso mientras se descarga el modelo de voz.",
                 "<strong>Ejecución en segundo plano:</strong> para reintentar los envíos pendientes cuando vuelve la conexión."],
            ]),
            ("derechos", "Tus derechos", [
                "Como el autor no recibe ni guarda tus datos, no hay nada que consultar, corregir ni borrar en sus servidores. Para borrar tus datos, borra las notas en la app, desinstálala o borra sus datos desde los ajustes de Android. Para cualquier duda, escribe a {mail}.",
            ]),
            ("web", "Esta web", [
                "Esta web está alojada en GitHub Pages y el APK se descarga desde GitHub Releases. GitHub recibe la dirección IP de quien visita la web o descarga el archivo. No usa cookies, analíticas ni fuentes de terceros.",
            ]),
            ("cambios", "Cambios", [
                "Si esta política cambia, se publicará aquí con una nueva fecha de actualización.",
            ]),
        ],
    },
    "ca": {
        "nav_how": "Com funciona",
        "nav_guide": "Guia d'ús",
        "nav_privacy": "Privacitat",
        "menu": "Obri el menú",
        "footer_home": "Inici",
        "home_title": "Voice2Mail · Parla i t'arriba per correu",
        "home_desc": "App gratuïta per a Android: toca el botó, parla i la nota t'arriba com a text al teu correu. Transcripció en el mòbil, sense comptes ni servidors.",
        "hero_kicker": "App gratuïta per a Android",
        "hero_h1": "Parla i t'arriba per correu",
        "hero_lead": "Toca el botó, digues allò que no vols oblidar i Voice2Mail ho passa a text i ho envia al teu correu, o al de qui tu tries. Sense comptes i, si vols, sense que l'àudio isca del mòbil.",
        "dl_btn": "Descarrega l'APK",
        "dl_small": "Android 8.0 o posterior",
        "guide_btn": "Com s'usa",
        "hero_shot_alt": "Pantalla principal de Voice2Mail: botó del micròfon, avís «Enviada a joan@exemple.com» i la llista de les últimes notes",
        "dl_kicker": "Descàrrega",
        "dl_h2": "Instal·la-la en el teu mòbil",
        "dl_steps": [
            "Descarrega l'arxiu des del mòbil en què la faràs servir.",
            "Si Android t'ho demana, permet que el navegador instal·le aplicacions d'origen desconegut.",
            "Si Play Protect avisa que l'app és desconeguda, prem «Més detalls» i després «Instal·la igualment».",
            "Obri l'app: un assistent et guia en quatre passos.",
        ],
        "dl_note": "L'app avisa quan hi ha una versió nova i la instal·la des de «Quant a», sense perdre les teues notes ni els ajustos.",
        "how_kicker": "Com funciona",
        "how_h2": "Configura-la una vegada i oblida-te'n",
        "steps": [
            ("Tria com i a on", "Un assistent et demana el permís del micròfon, com passar la veu a text i el teu compte de correu."),
            ("Toca i parla", "Un toc comença a gravar i un altre l'envia. Si ho prefereixes, mantín premut i solta en acabar."),
            ("T'arriba per correu", "En uns segons tens la nota com a text en la safata, a punt per a copiar, reenviar o arxivar."),
        ],
        "step_alts": [
            "Assistent de benvinguda amb el botó «Permet el micròfon»",
            "Gravació en curs amb el botó roig de parar, «Toca el botó per a enviar» i «Cancel·la»",
        ],
        "mail_from": "Voice2Mail",
        "mail_subject": "Nota de veu 19/12/2026 9:41",
        "mail_body": "Telefonar a la gestoria per a allò de l'IVA del trimestre i demanar cita per a dimarts.",
        "mail_footer": "Nota de veu del 19/12/2026 9:41 · 0:12 · transcrita en el mòbil · Enviat amb Voice2Mail",
        "features_h2": "Pensada per a apuntar coses sense parar-te",
        "features": [
            ("mic", "Un toc i a parlar", "Toca per a gravar i una altra vegada per a enviar, o mantín premut. Per a cancel·lar, llisca el dit fora del botó."),
            ("phone", "Transcripció en el mòbil", "Whisper funciona dins del telèfon: gratis, privat i sense connexió."),
            ("cloud", "O amb un servei en internet", "Amb la teua clau d'OpenAI, Groq o OpenRouter: més ràpid i precís, per cèntims l'hora."),
            ("mail", "El teu correu, els teus destinataris", "Envia amb el teu compte (Gmail, Outlook o un altre) a una o diverses adreces, amb l'assumpte que vulgues."),
            ("retry", "Sense cobertura, cap problema", "Si no hi ha xarxa, la nota espera i s'envia sola quan torna la connexió."),
            ("translate", "Valencià, castellà i anglés", "L'app i la transcripció, en els tres idiomes. Amb tema clar i fosc."),
        ],
        "engine_kicker": "Transcripció",
        "engine_h2": "Tu tries on es passa la veu a text",
        "engine_p": "Ho pots canviar quan vulgues en Configuració → Transcripció.",
        "engines": [
            ("phone", "En el mòbil", ["Gratis i privat: l'àudio no ix del telèfon", "Funciona sense connexió", "Descàrrega única del model de veu, amb Wi-Fi si vols", "Tarda una mica més que la durada de l'àudio"]),
            ("cloud", "Amb un servei en internet", ["Més ràpid i encerta més paraules", "Necessita connexió", "Amb la teua clau d'OpenAI, Groq o OpenRouter (la crees tu)", "Cost per ús: cèntims per hora d'àudio"]),
        ],
        "engine_shot_alt": "Ajustos de transcripció amb «En el mòbil» triat, el model Precís descarregant-se i l'idioma de la veu",
        "priv_kicker": "Privacitat",
        "priv_h2": "Tu decidixes per on passen les teues notes",
        "priv_p": "Voice2Mail no té comptes ni servidors propis. Les notes es guarden en el teu mòbil i s'envien amb el teu compte de correu. Només si tries transcriure per internet, la veu s'envia també al servei que tu indiques.",
        "priv_link": "Llig la política de privacitat",
        "priv_checks": [
            ("lock", "Sense comptes, sense analítiques i sense anuncis"),
            ("phone", "Amb el motor del mòbil, l'àudio no ix del telèfon"),
            ("shield", "Contrasenyes i claus guardades xifrades en el mòbil"),
        ],
        "thanks_kicker": "Agraïments",
        "thanks_h2": "Una idea de Jordi Martínez Espí",
        "thanks_p": "Voice2Mail va nàixer d'una idea de Jordi, de JM Informàtica. És gratuïta i sense anuncis: si et resulta útil, em pots convidar a un café.",
        "thanks_btn": "Convida'm a un café",
        # Guia
        "guide_title": "Guia d'ús · Voice2Mail",
        "guide_desc": "Com configurar Voice2Mail: compte de correu, contrasenya d'aplicació de Gmail, transcripció en el mòbil o per internet, gravar i enviar notes.",
        "guide_h1": "Guia d'ús",
        "guide_lead": "Tot el que necessites per a configurar Voice2Mail i traure-li profit.",
        "toc": "En esta pàgina",
        "guide": [
            ("primers-passos", "Primers passos", "asistente", [
                "La primera vegada que obris l'app, un assistent et guia en quatre passos:",
                ["<strong>Micròfon:</strong> prem «Permet el micròfon». Sense este permís no es pot gravar.",
                 "<strong>Transcripció:</strong> tria si la veu es passa a text en el mòbil o amb un servei en internet (més avall t'expliquem quin convé).",
                 "<strong>Correu:</strong> el teu compte per a enviar i les adreces que rebran les notes.",
                 "<strong>Ja està!</strong> Si has triat el mòbil, el model de veu es descarrega llavors. Pots gravar mentrestant: les notes es transcriuen en acabar."],
                "Tot es pot canviar després des de Configuració (la icona dels controls, dalt a la dreta).",
            ]),
            ("correu", "Compte de correu", "correo", [
                "Voice2Mail envia les notes amb el teu compte (SMTP). Tria Gmail, Outlook o «Un altre» i ompli la teua adreça i la contrasenya.",
                "<strong>Gmail</strong> no accepta la teua contrasenya normal. Necessites una <em>contrasenya d'aplicació</em>:",
                ["Activa la verificació en dos passos en el teu compte de Google, si no la tens.",
                 "Obri <a href=\"https://myaccount.google.com/apppasswords\">myaccount.google.com/apppasswords</a> (en l'app, l'enllaç «Crea la contrasenya d'aplicació»).",
                 "Escriu un nom, per exemple «Voice2Mail», i prem Crea.",
                 "Copia les 16 lletres i apega-les en l'app. No cal respectar els espais."],
                "<strong>Outlook i Microsoft 365:</strong> Microsoft està retirant l'enviament amb usuari i contrasenya. Si falla, usa Gmail o un altre compte.",
                "<strong>Un altre proveïdor:</strong> escriu el servidor SMTP, el port i la seguretat que indique el teu proveïdor (normalment port 465 amb SSL o 587 amb STARTTLS).",
                "En «Envia les notes a» pots posar una o diverses adreces separades per comes. Prem <strong>«Envia un correu de prova»</strong> per a comprovar que tot funciona.",
            ]),
            ("transcripcio", "Transcripció", "movil", [
                "<strong>En el mòbil.</strong> Usa Whisper dins del telèfon: és gratis, privat i funciona sense connexió. Abans de descarregar el model, l'app et pregunta i et deixa esperar a tindre Wi-Fi. Hi ha tres models:",
                [("Ràpid · 162 MB", "unes quatre vegades més ràpid, però comet bastants més errors."),
                 ("Precís · 377 MB", "molt bona qualitat en castellà; en valencià confon algunes paraules. Recomanat."),
                 ("Màxima qualitat · 1 GB", "el que millor entén el valencià. Necessita un mòbil amb 6 GB de RAM o més.")],
                "<strong>Amb un servei en internet.</strong> L'àudio s'envia a OpenAI, Groq o OpenRouter amb una clau teua. Amb OpenRouter tries el model: GPT Transcribe o Whisper large v3 turbo. És més ràpid i encerta més, i costa cèntims per hora d'àudio. Crea la clau en <a href=\"https://platform.openai.com/api-keys\">platform.openai.com</a>, <a href=\"https://console.groq.com/keys\">console.groq.com</a> o <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, apega-la en l'app i prem «Prova la clau».",
                "<strong>Idioma de la veu.</strong> «El de l'aplicació» usa l'idioma que tens en l'app; «Automàtic» el detecta en cada nota. Si parles en valencià, tria <strong>Valencià</strong>: el model escriu a vegades formes del català central i l'app les canvia per les valencianes (<em>aquest → este</em>, <em>avui → hui</em>).",
            ]),
            ("openrouter", "Triar el model a OpenRouter", "openrouter", [
                "Amb OpenRouter tries <strong>gpt-transcribe</strong> (más preciso) o <strong>whisper-large-v3-turbo</strong> (más barato), i l'app guarda en cada nota el model que la va transcriure. Crea la teua clau a <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, apega-la en l'app i prem «Prova la clau».",
            ]),
            ("gravar", "Gravar una nota", "grabando", [
                ["<strong>Toca</strong> el botó: comença a gravar i no cal mantindre'l. Torna a tocar-lo per a enviar, o prem «Cancel·la».",
                 "<strong>Mantín premut</strong> mentre parles i solta per a enviar. Per a cancel·lar, llisca el dit fora del botó abans de soltar.",
                 "Mentre graves veus el temps i el nivell de la veu. Si vols, el mòbil vibra en començar i en acabar (Configuració → Vibra en gravar)."],
                "Davall del botó veus a qui s'enviarà la nota i, en acabar, l'avís «Enviada a…».",
            ]),
            ("notes", "Les teues notes", "seleccion", [
                "En «Últimes notes» veus cada nota amb el seu estat: s'està transcrivint, enviada, sense xarxa o amb error. Toca-la per a veure el text complet.",
                ["<strong>Sense xarxa:</strong> no cal fer res. L'app ho torna a provar sola quan torna la connexió.",
                 "<strong>Error:</strong> la nota explica què ha passat (per exemple, una contrasenya incorrecta) i té un botó per a tornar-ho a provar o revisar la configuració.",
                 "Des d'una nota pots copiar el text, compartir-lo amb una altra app, reenviar-la o esborrar-la.",
                 "<strong>Esborrar-ne diverses alhora:</strong> mantín premuda una nota per a començar a seleccionar, toca les altres que vulgues (o «Selecciona-les totes», dalt) i prem la paperera. S'esborren també les gravacions; els correus ja enviats no canvien. Per a eixir sense esborrar, prem la ✕ o arrere."],
                "Amb <strong>«Revisa abans d'enviar»</strong> l'app t'ensenya el text abans d'enviar-lo perquè el corregisques.",
            ]),
            ("ajustos", "Altres ajustos", "configuracion", [
                ["<strong>Assumpte:</strong> pots usar variables: {fecha}, {hora}, {duracion}, {inicio} (les primeres paraules de la nota), {resumen} (un resum de la nota amb IA, o les primeres paraules si no l'actives), {modelo} (p. ex. gpt-transcribe) i {motor} (proveïdor i model, p. ex. OpenRouter · gpt-transcribe). A «Paraules de l'inici» tries entre 3 i 15 paraules. El resum amb IA només està disponible amb transcripció per internet; usa un model barat del mateix proveïdor i la mateixa clau.",
                 "<strong>Adjunta l'àudio:</strong> el correu porta també la gravació.",
                 "<strong>Conserva l'àudio:</strong> quants dies es guarda la gravació en el mòbil després d'enviar-la.",
                 "<strong>Idioma i tema:</strong> valencià, castellà o anglés; clar, fosc o segons el sistema."],
            ]),
            ("actualitzacions", "Actualitzacions", None, [
                "L'app comprova cada 12 hores si hi ha una versió nova i t'avisa. També la pots buscar en «Quant a» (la icona <em>i</em> de la pantalla principal). La descàrrega es comprova abans d'instal·lar-la.",
            ]),
            ("problemes", "Si alguna cosa falla", None, [
                [("No arriba el correu", "Mira en la carpeta de correu brossa i usa «Envia un correu de prova». En Gmail, comprova que uses la contrasenya d'aplicació i no la teua."),
                 ("S'equivoca en algunes paraules", "Tria l'idioma de la veu en lloc d'«Automàtic». Si parles en valencià, prova el model «Màxima qualitat» o el servei per internet."),
                 ("Tarda molt a transcriure", "En el mòbil, una nota tarda una mica més del que dura. El model «Ràpid» o el servei per internet van més de pressa."),
                 ("Sense permís per al micròfon", "Activa'l en els ajustos d'Android → Aplicacions → Voice2Mail → Permisos.")],
                "Un altre dubte? Escriu-me a {mail}.",
            ]),
        ],
        # Privacitat
        "privacy_title": "Política de privacitat · Voice2Mail",
        "privacy_desc": "Política de privacitat de Voice2Mail: sense comptes ni servidors propis; les notes es guarden en el teu mòbil i s'envien amb el teu correu.",
        "privacy_h1": "Política de privacitat",
        "updated": "Última actualització: 22 de desembre de 2026",
        "summary": "<strong>En resum:</strong> Voice2Mail no té comptes ni servidors propis i no arreplega dades per al seu autor. Les teues notes es guarden en el teu mòbil i s'envien amb el teu compte de correu a les adreces que tries. La veu només s'envia a un servei de transcripció si tu ho tries i ho acceptes.",
        "legal": [
            ("responsable", "Responsable", [
                "David Martínez Peña, desenvolupador de l'app. Contacte: {mail}.",
            ]),
            ("dades", "Dades que guarda l'app", [
                "Les notes (text, data i durada), les gravacions i els ajustos es guarden en l'emmagatzematge intern del mòbil. Les gravacions s'esborren en enviar la nota o passats els dies que tries en «Conserva l'àudio».",
                "La contrasenya del correu i la clau d'API es guarden xifrades amb el magatzem de claus d'Android.",
                "Si tens activada la còpia de seguretat d'Android, el sistema pot incloure les notes i els ajustos en la còpia del teu compte de Google, segons la configuració del telèfon.",
            ]),
            ("transcripcio", "Transcripció", [
                "<strong>En el mòbil:</strong> l'àudio es processa dins del telèfon i no s'envia enlloc. El model de veu es descarrega una vegada des de Hugging Face (huggingface.co), que rep l'adreça IP del mòbil.",
                "<strong>Amb un servei en internet:</strong> l'àudio de cada nota s'envia a OpenAI, Groq o OpenRouter, segons tries, amb la teua clau. L'app et demana permís abans. OpenRouter el reenvia a l'empresa que executa el model. Si actives el resum amb IA, el text transcrit també s'envia al mateix proveïdor. El tractament el regixen les seues polítiques: <a href=\"https://openai.com/policies/privacy-policy/\">OpenAI</a>, <a href=\"https://groq.com/privacy-policy/\">Groq</a> i <a href=\"https://openrouter.ai/privacy\">OpenRouter</a>.",
            ]),
            ("correu", "Enviament per correu", [
                "Les notes s'envien des del teu compte de correu, a través del servidor SMTP que configures, a les adreces que tu tries. Si actives «Adjunta l'àudio», el correu porta també la gravació. El tractament en el teu proveïdor de correu el regix la seua pròpia política.",
            ]),
            ("actualitzacions", "Actualitzacions", [
                "Només en la versió que es descarrega d'esta web (en Google Play les actualitzacions les gestiona la botiga): l'app descarrega com a molt cada 12 hores un arxiu públic ({domain}/version.json) per a saber si hi ha una versió nova, i l'APK des de GitHub si decidixes instal·lar-la. Estes peticions no inclouen cap dada teua; com en qualsevol connexió, el servidor rep l'adreça IP.",
            ]),
            ("permisos", "Permisos", [
                ["<strong>Micròfon:</strong> per a gravar les notes, només mentre graves.",
                 "<strong>Internet i estat de la xarxa:</strong> per a enviar els correus, transcriure per internet, descarregar el model i saber si hi ha Wi-Fi.",
                 "<strong>Instal·lar aplicacions:</strong> només en la versió d'esta web, per a instal·lar les actualitzacions de la mateixa app.",
                 "<strong>Notificacions i servei en primer pla:</strong> per a mostrar el progrés mentre es descarrega el model de veu.",
                 "<strong>Execució en segon pla:</strong> per a tornar a provar els enviaments pendents quan torna la connexió."],
            ]),
            ("drets", "Els teus drets", [
                "Com que l'autor no rep ni guarda les teues dades, no hi ha res a consultar, corregir ni esborrar en els seus servidors. Per a esborrar les teues dades, esborra les notes en l'app, desinstal·la-la o esborra'n les dades des dels ajustos d'Android. Per a qualsevol dubte, escriu a {mail}.",
            ]),
            ("web", "Esta web", [
                "Esta web està allotjada en GitHub Pages i l'APK es descarrega des de GitHub Releases. GitHub rep l'adreça IP de qui visita la web o descarrega l'arxiu. No usa galetes, analítiques ni fonts de tercers.",
            ]),
            ("canvis", "Canvis", [
                "Si esta política canvia, es publicarà ací amb una nova data d'actualització.",
            ]),
        ],
    },
    "en": {
        "nav_how": "How it works",
        "nav_guide": "User guide",
        "nav_privacy": "Privacy",
        "menu": "Open menu",
        "footer_home": "Home",
        "home_title": "Voice2Mail · Talk and get it by email",
        "home_desc": "Free Android app: tap the button, talk and the note arrives as text in your inbox. On-device transcription, no accounts, no servers.",
        "hero_kicker": "Free app for Android",
        "hero_h1": "Talk and get it by email",
        "hero_lead": "Tap the button, say what you don't want to forget and Voice2Mail turns it into text and emails it to you, or to whoever you choose. No accounts and, if you like, the audio never leaves your phone.",
        "dl_btn": "Download APK",
        "dl_small": "Android 8.0 or later",
        "guide_btn": "How to use it",
        "hero_shot_alt": "Voice2Mail main screen: microphone button, “Sent to john@example.com” notice and the list of recent notes",
        "dl_kicker": "Download",
        "dl_h2": "Install it on your phone",
        "dl_steps": [
            "Download the file on the phone where you will use it.",
            "If Android asks, allow the browser to install apps from unknown sources.",
            "If Play Protect warns that the app is unknown, tap “More details” and then “Install anyway”.",
            "Open the app: a wizard guides you through four steps.",
        ],
        "dl_note": "The app tells you when there is a new version and installs it from “About”, keeping your notes and settings.",
        "how_kicker": "How it works",
        "how_h2": "Set it up once and forget about it",
        "steps": [
            ("Choose how and where", "A wizard asks for the microphone permission, how to turn speech into text and your email account."),
            ("Tap and talk", "One tap starts recording and another sends it. If you prefer, hold the button and let go when you finish."),
            ("It arrives by email", "Seconds later the note is in your inbox as text, ready to copy, forward or file."),
        ],
        "step_alts": [
            "Welcome wizard with the “Allow the microphone” button",
            "Recording in progress with the red stop button, “Tap the button to send” and “Cancel”",
        ],
        "mail_from": "Voice2Mail",
        "mail_subject": "Voice note 12/19/2026 09:41",
        "mail_body": "Call the accountant about the quarterly VAT and book an appointment for Tuesday.",
        "mail_footer": "Voice note of 12/19/2026 09:41 · 0:12 · transcribed on the phone · Sent with Voice2Mail",
        "features_h2": "Made for jotting things down on the go",
        "features": [
            ("mic", "One tap and talk", "Tap to record and again to send, or hold the button. To cancel, slide your finger off the button."),
            ("phone", "On-device transcription", "Whisper runs inside the phone: free, private and offline."),
            ("cloud", "Or with an online service", "With your own OpenAI, Groq or OpenRouter key: faster and more accurate, for cents an hour."),
            ("mail", "Your email, your recipients", "Send with your own account (Gmail, Outlook or another) to one or more addresses, with the subject you like."),
            ("retry", "No signal, no problem", "Without a connection the note waits and is sent as soon as you are back online."),
            ("translate", "Spanish, Valencian and English", "The app and the transcription, in all three languages. With light and dark themes."),
        ],
        "engine_kicker": "Transcription",
        "engine_h2": "You choose where speech becomes text",
        "engine_p": "You can change it at any time in Settings → Transcription.",
        "engines": [
            ("phone", "On the phone", ["Free and private: the audio never leaves the phone", "Works offline", "One-off download of the speech model, over Wi-Fi if you like", "Takes a little longer than the audio itself"]),
            ("cloud", "With an online service", ["Faster and gets more words right", "Needs a connection", "With your own OpenAI, Groq or OpenRouter key (you create it)", "Pay per use: cents per hour of audio"]),
        ],
        "engine_shot_alt": "Transcription settings with “On the phone” selected, the Accurate model downloading and the speech language",
        "priv_kicker": "Privacy",
        "priv_h2": "You decide where your notes go",
        "priv_p": "Voice2Mail has no accounts and no servers of its own. Notes are stored on your phone and sent with your own email account. Only if you choose online transcription, your voice is also sent to the service you pick.",
        "priv_link": "Read the privacy policy",
        "priv_checks": [
            ("lock", "No accounts, no analytics and no ads"),
            ("phone", "With the on-device engine, the audio never leaves the phone"),
            ("shield", "Passwords and keys stored encrypted on the phone"),
        ],
        "thanks_kicker": "Thanks",
        "thanks_h2": "An idea by Jordi Martínez Espí",
        "thanks_p": "Voice2Mail started as an idea by Jordi, from JM Informática. It is free and ad-free: if you find it useful, you can buy me a coffee.",
        "thanks_btn": "Buy me a coffee",
        # Guide
        "guide_title": "User guide · Voice2Mail",
        "guide_desc": "How to set up Voice2Mail: email account, Gmail app password, on-device or online transcription, recording and sending notes.",
        "guide_h1": "User guide",
        "guide_lead": "Everything you need to set up Voice2Mail and make the most of it.",
        "toc": "On this page",
        "guide": [
            ("getting-started", "Getting started", "asistente", [
                "The first time you open the app, a wizard guides you through four steps:",
                ["<strong>Microphone:</strong> tap “Allow the microphone”. Without this permission the app cannot record.",
                 "<strong>Transcription:</strong> choose whether speech becomes text on the phone or with an online service (see below for which to pick).",
                 "<strong>Email:</strong> the account to send from and the addresses that will receive the notes.",
                 "<strong>All set!</strong> If you chose the phone, the speech model downloads now. You can record meanwhile: notes are transcribed when it finishes."],
                "You can change everything later in Settings (the sliders icon, top right).",
            ]),
            ("email", "Email account", "correo", [
                "Voice2Mail sends notes with your own account (SMTP). Choose Gmail, Outlook or “Other” and fill in your address and password.",
                "<strong>Gmail</strong> does not accept your normal password. You need an <em>app password</em>:",
                ["Turn on 2-Step Verification in your Google account, if it is not on yet.",
                 "Open <a href=\"https://myaccount.google.com/apppasswords\">myaccount.google.com/apppasswords</a> (in the app, the “Create the app password” link).",
                 "Type a name, for example “Voice2Mail”, and tap Create.",
                 "Copy the 16 letters and paste them in the app. Spaces don't matter."],
                "<strong>Outlook and Microsoft 365:</strong> Microsoft is retiring sending with user name and password. If it fails, use Gmail or another account.",
                "<strong>Other providers:</strong> enter the SMTP server, port and security your provider gives you (usually port 465 with SSL or 587 with STARTTLS).",
                "In “Send the notes to” you can enter one or more addresses separated by commas. Tap <strong>“Send a test email”</strong> to check that everything works.",
            ]),
            ("transcription", "Transcription", "movil", [
                "<strong>On the phone.</strong> Whisper runs inside the phone: free, private and offline. Before downloading the model, the app asks you and lets you wait for Wi-Fi. There are three models:",
                [("Fast · 162 MB", "about four times faster, but makes quite a few more mistakes."),
                 ("Accurate · 377 MB", "very good quality in Spanish; in Valencian it gets some words wrong. Recommended."),
                 ("Best quality · 1 GB", "the best at understanding Valencian. Needs a phone with 6 GB of RAM or more.")],
                "<strong>With an online service.</strong> The audio is sent to OpenAI, Groq or OpenRouter with your own key. With OpenRouter you choose the model: GPT Transcribe or Whisper large v3 turbo. It is faster and more accurate, and costs cents per hour of audio. Create the key at <a href=\"https://platform.openai.com/api-keys\">platform.openai.com</a>, <a href=\"https://console.groq.com/keys\">console.groq.com</a> or <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, paste it in the app and tap “Test the key”.",
                "<strong>Speech language.</strong> “Same as the app” uses the language the app is in; “Automatic” detects it for each note. If you speak Valencian, choose <strong>Valencià</strong>: the model sometimes writes Central Catalan forms and the app changes them to Valencian ones (<em>aquest → este</em>, <em>avui → hui</em>).",
            ]),
            ("openrouter", "Choosing the model in OpenRouter", "openrouter", [
                "With OpenRouter you choose <strong>gpt-transcribe</strong> (more accurate) or <strong>whisper-large-v3-turbo</strong> (cheaper), and the app saves in each note the model that transcribed it. Create your key at <a href=\"https://openrouter.ai/keys\">openrouter.ai</a>, paste it in the app and tap “Test the key”.",
            ]),
            ("recording", "Recording a note", "grabando", [
                ["<strong>Tap</strong> the button: recording starts and you don't need to hold it. Tap again to send, or press “Cancel”.",
                 "<strong>Hold</strong> while you talk and let go to send. To cancel, slide your finger off the button before letting go.",
                 "While recording you see the time and the voice level. If you like, the phone vibrates when it starts and stops (Settings → Vibrate when recording)."],
                "Below the button you see who the note will be sent to and, when it is done, the “Sent to…” notice.",
            ]),
            ("notes", "Your notes", "seleccion", [
                "“Recent notes” shows each note with its status: transcribing, sent, offline or failed. Tap it to see the full text.",
                ["<strong>Offline:</strong> nothing to do. The app tries again by itself when the connection is back.",
                 "<strong>Failed:</strong> the note explains what happened (for example, a wrong password) and has a button to retry or check the settings.",
                 "From a note you can copy the text, share it with another app, send it again or delete it.",
                 "<strong>Delete several at once:</strong> touch and hold a note to start selecting, tap the others you want (or “Select all”, at the top) and press the bin. Their recordings are deleted too; emails already sent are not affected. To leave without deleting, press ✕ or back."],
                "With <strong>“Review before sending”</strong> the app shows you the text before it goes out so you can fix it.",
            ]),
            ("settings", "Other settings", "configuracion", [
                ["<strong>Subject:</strong> you can use variables: {date}, {time}, {duration}, {start} (the first words of the note), {resumen} (an AI summary of the note, or the first words if you turn it off), {model} (e.g. gpt-transcribe) and {engine} (provider and model, e.g. OpenRouter · gpt-transcribe). Under “Opening words” you choose between 3 and 15 words. The AI summary is only available with online transcription; it uses a cheap model from the same provider and your same key.",
                 "<strong>Attach the audio:</strong> the email also carries the recording.",
                 "<strong>Keep the audio:</strong> how many days the recording stays on the phone after sending.",
                 "<strong>Language and theme:</strong> Spanish, Valencian or English; light, dark or system."],
            ]),
            ("updates", "Updates", None, [
                "The app checks every 12 hours for a new version and lets you know. You can also check from “About” (the <em>i</em> icon on the main screen). The download is verified before installing.",
            ]),
            ("troubleshooting", "If something goes wrong", None, [
                [("The email doesn't arrive", "Check the spam folder and use “Send a test email”. With Gmail, make sure you use the app password, not your own."),
                 ("Some words come out wrong", "Choose the speech language instead of “Automatic”. If you speak Valencian, try the “Best quality” model or the online service."),
                 ("Transcription takes long", "On the phone a note takes a little longer than it lasts. The “Fast” model or the online service are quicker."),
                 ("No microphone permission", "Turn it on in Android settings → Apps → Voice2Mail → Permissions.")],
                "Any other question? Write to {mail}.",
            ]),
        ],
        # Privacy
        "privacy_title": "Privacy policy · Voice2Mail",
        "privacy_desc": "Voice2Mail privacy policy: no accounts or servers of its own; notes are stored on your phone and sent with your email.",
        "privacy_h1": "Privacy policy",
        "updated": "Last updated: 22 December 2026",
        "summary": "<strong>In short:</strong> Voice2Mail has no accounts or servers of its own and collects no data for its author. Your notes are stored on your phone and sent with your own email account to the addresses you choose. Your voice is only sent to a transcription service if you choose it and agree to it.",
        "legal": [
            ("controller", "Controller", [
                "David Martínez Peña, the app's developer. Contact: {mail}.",
            ]),
            ("data", "Data the app stores", [
                "Notes (text, date and length), recordings and settings are stored in the phone's internal storage. Recordings are deleted when the note is sent or after the days you choose in “Keep the audio”.",
                "The email password and the API key are stored encrypted with the Android keystore.",
                "If Android backup is on, the system may include notes and settings in your Google account backup, depending on your phone's settings.",
            ]),
            ("transcription", "Transcription", [
                "<strong>On the phone:</strong> the audio is processed inside the phone and sent nowhere. The speech model is downloaded once from Hugging Face (huggingface.co), which receives the phone's IP address.",
                "<strong>With an online service:</strong> the audio of each note is sent to OpenAI, Groq or OpenRouter, as you choose, with your own key. The app asks for your permission first. OpenRouter forwards it to the company that runs the model. If you turn on the AI summary, the transcribed text is also sent to that same provider. Their policies apply: <a href=\"https://openai.com/policies/privacy-policy/\">OpenAI</a>, <a href=\"https://groq.com/privacy-policy/\">Groq</a> and <a href=\"https://openrouter.ai/privacy\">OpenRouter</a>.",
            ]),
            ("email", "Sending by email", [
                "Notes are sent from your email account, through the SMTP server you set up, to the addresses you choose. If you turn on “Attach the audio”, the email also carries the recording. Your email provider's own policy applies there.",
            ]),
            ("updates", "Updates", [
                "Only in the version downloaded from this website (on Google Play the store handles updates): at most every 12 hours the app downloads a public file ({domain}/version.json) to know whether there is a new version, and the APK from GitHub if you decide to install it. These requests include none of your data; as with any connection, the server receives the IP address.",
            ]),
            ("permissions", "Permissions", [
                ["<strong>Microphone:</strong> to record notes, only while recording.",
                 "<strong>Internet and network state:</strong> to send emails, transcribe online, download the model and know whether you are on Wi-Fi.",
                 "<strong>Install apps:</strong> only in the version from this website, to install updates of the app itself.",
                 "<strong>Notifications and foreground service:</strong> to show progress while the speech model downloads.",
                 "<strong>Background work:</strong> to retry pending sends when the connection is back."],
            ]),
            ("rights", "Your rights", [
                "As the author neither receives nor stores your data, there is nothing to access, correct or delete on any server. To delete your data, delete the notes in the app, uninstall it or clear its data in Android settings. For any question, write to {mail}.",
            ]),
            ("website", "This website", [
                "This website is hosted on GitHub Pages and the APK is downloaded from GitHub Releases. GitHub receives the IP address of whoever visits the site or downloads the file. It uses no cookies, analytics or third-party fonts.",
            ]),
            ("changes", "Changes", [
                "If this policy changes, it will be published here with a new date.",
            ]),
        ],
    },
}

# ---------------------------------------------------------------------- iconos

def svg(paths, size=28, color="#12707a", width=1.7):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')

ICONS = {
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>',
    "cloud": '<path d="M7 18a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 9.5a4 4 0 0 1-.5 8.5H7z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "retry": '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/><path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/>',
    "translate": '<path d="M4 5h9M8.5 3v2M6 5c0 4 3 7 6 8M11 5c0 4-3 8-7 9"/><path d="M13 21l4-9 4 9M14.5 18h5"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "download": '<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 21h14"/>',
    "coffee": '<path d="M4 8h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8z"/><path d="M17 10h1.5a2.5 2.5 0 0 1 0 5H17"/><path d="M8 2v3M12 2v3"/>',
}

# ----------------------------------------------------------------- plantillas

def rel(from_slug, to_slug):
    """Ruta relativa entre dos páginas (funciona con o sin dominio propio)."""
    depth = from_slug.count("/")
    return "../" * depth + to_slug if (to_slug or depth) else "./"


def layout(lang, page, title, desc, hero, main):
    t = TEXTS[lang]
    slug = SLUGS[page][lang]
    a = lambda p: rel(slug, SLUGS[p][lang])  # noqa: E731
    asset = lambda f: rel(slug, "assets/" + f)  # noqa: E731
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{BASE_URL}/{SLUGS[page][l]}">' for l in LANGS
    )
    lang_links = "".join(
        f'<a href="{rel(slug, SLUGS[page][l])}" hreflang="{l}" lang="{l}"'
        + (' aria-current="true"' if l == lang else "")
        + f">{l.upper()}</a>"
        for l in LANGS
    )
    cur = lambda p: ' aria-current="page"' if p == page else ""  # noqa: E731
    nav = (
        f'<a href="{a("home")}#como-funciona">{t["nav_how"]}</a>'
        f'<a href="{a("guide")}"{cur("guide")}>{t["nav_guide"]}</a>'
        f'<a href="{a("privacy")}"{cur("privacy")}>{t["nav_privacy"]}</a>'
        f'<div class="lang">{lang_links}</div>'
    )
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{BASE_URL}/{slug}">
{alternates}
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{BASE_URL}/assets/img/icono.png">
<meta name="theme-color" content="#0b4c53">
<link rel="icon" type="image/png" href="{asset('img/favicon.png')}">
<link rel="apple-touch-icon" href="{asset('img/apple-touch-icon.png')}">
<link rel="stylesheet" href="{asset('style.css')}?v={CSS_VERSION}">
</head>
<body>
<section class="hero">
<div class="wrap">
<header class="topbar">
<a class="brand" href="{a('home')}"><img src="{asset('img/icono.png')}" alt="" width="44" height="44">Voice2Mail</a>
<nav class="nav" aria-label="Principal">{nav}</nav>
<details class="menu"><summary aria-label="{t['menu']}">{svg(ICONS['menu'], 26, '#ffffff', 2)}</summary><nav class="nav" aria-label="Principal">{nav}</nav></details>
</header>
{hero}
</div>
</section>
<main>
{main}
</main>
<footer class="footer">
<div class="wrap">
<div class="footer-brand"><img src="{asset('img/icono.png')}" alt="" width="32" height="32"><span>© {YEAR} Voice2Mail · <a href="{AUTHOR_SITE}">martinezpenya.es</a></span></div>
<nav aria-label="Pie">
<a href="{a('home')}">{t['footer_home']}</a>
<a href="{a('guide')}">{t['nav_guide']}</a>
<a href="{a('privacy')}">{t['nav_privacy']}</a>
<a href="mailto:{EMAIL}">{EMAIL}</a>
</nav>
</div>
</footer>
</body>
</html>
"""


def shot(slug, name, lang, alt, cls="step-shot", lazy=True):
    """Captura de la app (capturas.py): 540 px de ancho."""
    from PIL import Image
    w, h = Image.open(ROOT / f"src/img/pantalla_{name}_{lang}.webp").size
    loading = ' loading="lazy"' if lazy else ""
    return (f'<img class="{cls}" src="{rel(slug, f"assets/img/pantalla_{name}_{lang}.webp")}" '
            f'alt="{escape(alt)}" width="{w}" height="{h}"{loading}>')


def page_home(lang):
    t = TEXTS[lang]
    slug = SLUGS["home"][lang]
    hero = f"""<div class="hero-body">
<div class="stack" style="gap:26px">
<div class="kicker">{t['hero_kicker']}</div>
<h1>{t['hero_h1']}</h1>
<p class="lead">{t['hero_lead']}</p>
<div class="actions">
<a class="btn btn-light" href="{APK_URL}">{svg(ICONS['download'], 24, '#0b4c53', 1.9)}<span class="btn-2l"><small>{t['dl_small']}</small><span>{t['dl_btn']}</span></span></a>
<a class="btn btn-ghost" href="{rel(slug, SLUGS['guide'][lang])}">{t['guide_btn']}</a>
</div>
</div>
<div class="hero-phone">{shot(slug, 'inicio', lang, t['hero_shot_alt'], cls='', lazy=False)}</div>
</div>"""
    mail = f"""<div class="mail" role="img" aria-label="{escape(t['mail_subject'])}">
<div class="mail-head"><span class="mail-avatar">{svg(ICONS['mic'], 20, '#ffffff', 2)}</span>
<div><strong>{t['mail_from']}</strong><span class="muted">{t['mail_subject']}</span></div></div>
<p>{t['mail_body']}</p>
<p class="mail-foot">{t['mail_footer']}</p>
</div>"""
    visuals = [
        shot(slug, "asistente", lang, t["step_alts"][0]),
        shot(slug, "grabando", lang, t["step_alts"][1]),
        mail,
    ]
    steps = "".join(
        f'<li class="card">{visuals[i - 1]}<div class="num">{i}</div><h3>{h}</h3><p class="muted">{p}</p></li>'
        for i, (h, p) in enumerate(t["steps"], 1)
    )
    features = "".join(
        f'<div class="feature">{svg(ICONS[ic], 30)}<div><h3>{h}</h3><p class="muted">{p}</p></div></div>'
        for ic, h, p in t["features"]
    )
    engines = "".join(
        f'<div class="card engine"><div class="icon-tile">{svg(ICONS[ic], 26, "#0b4c53", 1.8)}</div><h3>{h}</h3>'
        f'<ul class="ticks">' + "".join(f"<li>{svg(ICONS['check'], 18, '#12707a', 2.2)}{x}</li>" for x in pts) + "</ul></div>"
        for ic, h, pts in t["engines"]
    )
    checks = "".join(f"<li>{svg(ICONS[ic], 24, '#12707a', 1.8)}{txt}</li>" for ic, txt in t["priv_checks"])
    dl_steps = "".join(
        f'<li><span class="dot">{i}</span><p>{p}</p></li>' for i, p in enumerate(t["dl_steps"], 1)
    )
    main = f"""<section class="section band-white" id="descargar"><div class="wrap two-col">
<div class="stack"><div class="kicker">{t['dl_kicker']}</div><h2 class="section-title">{t['dl_h2']}</h2>
<div class="actions"><a class="btn btn-dark" href="{APK_URL}">{svg(ICONS['download'], 24, '#ffffff', 1.9)}{t['dl_btn']}</a></div></div>
<div class="stack" style="gap:24px"><ol class="placements" style="margin:0">{dl_steps}</ol><p class="muted">{t['dl_note']}</p></div>
</div></section>
<section class="section" id="como-funciona"><div class="wrap">
<div class="stack"><div class="kicker">{t['how_kicker']}</div><h2 class="section-title">{t['how_h2']}</h2></div>
<ol class="steps grid-3">{steps}</ol>
</div></section>
<section class="section" id="funciones" style="padding-top:0"><div class="wrap">
<h2 class="section-title">{t['features_h2']}</h2>
<div class="grid-3 features">{features}</div>
</div></section>
<section class="section band-white" id="transcripcion"><div class="wrap engine-wrap">
<div class="stack" style="gap:20px"><div class="kicker">{t['engine_kicker']}</div><h2 class="section-title">{t['engine_h2']}</h2>
<div class="grid-2 engines">{engines}</div>
<p class="muted">{t['engine_p']}</p></div>
<div class="shot engine-shot">{shot(slug, 'movil', lang, t['engine_shot_alt'], cls='', lazy=False)}</div>
</div></section>
<section class="section"><div class="wrap privacy">
<div class="stack"><div class="kicker">{t['priv_kicker']}</div><h2 class="section-title">{t['priv_h2']}</h2>
<p class="muted" style="font-size:18px">{t['priv_p']}</p>
<a href="{rel(slug, SLUGS['privacy'][lang])}" style="font-weight:600">{t['priv_link']}</a></div>
<ul class="checks">{checks}</ul>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
<div class="cta"><div class="stack" style="gap:12px;max-width:760px"><div class="kicker">{t['thanks_kicker']}</div><h2>{t['thanks_h2']}</h2>
<p>{t['thanks_p'].replace('JM Informàtica', f'<a href="{IDEA_SITE}">JM Informàtica</a>').replace('JM Informática', f'<a href="{IDEA_SITE}">JM Informática</a>')}</p></div>
<a class="btn btn-light" href="{COFFEE}">{svg(ICONS['coffee'], 22, '#0b4c53', 1.9)}{t['thanks_btn']}</a></div>
</div></section>"""
    return layout(lang, "home", t["home_title"], t["home_desc"], hero, main)


def blocks(items, mail):
    """Párrafos (str), listas (list de str) y listas de definiciones (list de tuplas)."""
    out = ""
    for b in items:
        if isinstance(b, list) and b and isinstance(b[0], tuple):
            out += '<dl class="defs">' + "".join(f"<dt>{h}</dt><dd>{p}</dd>" for h, p in b) + "</dl>"
        elif isinstance(b, list):
            out += "<ul>" + "".join(f"<li>{x}</li>" for x in b) + "</ul>"
        else:
            out += "<p>" + b.replace("{mail}", mail).replace("{domain}", DOMAIN) + "</p>"
    return out


def page_guide(lang):
    t = TEXTS[lang]
    slug = SLUGS["guide"][lang]
    hero = f"""<div class="hero-body single" style="padding-top:40px;padding-bottom:72px">
<div class="stack"><h1 style="font-size:clamp(40px,5vw,60px)">{t['guide_h1']}</h1>
<p class="lead">{t['guide_lead']}</p></div></div>"""
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    sections, toc = [], []
    for anchor, heading, img, items in t["guide"]:
        pic = f'<div class="shot guide-shot">{shot(slug, img, lang, heading, cls="")}</div>' if img else ""
        sections.append(
            f'<section id="{anchor}" class="guide-sec{" with-shot" if img else ""}">'
            f'<div><h2>{heading}</h2>{blocks(items, mail)}</div>{pic}</section>'
        )
        toc.append(f'<a href="#{anchor}">{heading}</a>')
    main = f"""<section class="section" style="padding-top:64px"><div class="wrap legal">
<article>{''.join(sections)}</article>
<aside class="toc"><div class="kicker">{t['toc']}</div><nav aria-label="{t['toc']}" class="stack" style="gap:10px">{''.join(toc)}</nav></aside>
</div></section>"""
    return layout(lang, "guide", t["guide_title"], t["guide_desc"], hero, main)


def page_privacy(lang):
    t = TEXTS[lang]
    hero = f"""<div class="hero-body single" style="padding-top:40px;padding-bottom:72px">
<div class="stack"><h1 style="font-size:clamp(40px,5vw,60px)">{t['privacy_h1']}</h1>
<p class="lead">{t['updated']}</p></div></div>"""
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    sections, toc = [], []
    for anchor, heading, paras in t["legal"]:
        sections.append(f'<section id="{anchor}"><h2>{heading}</h2>{blocks(paras, mail)}</section>')
        toc.append(f'<a href="#{anchor}">{heading}</a>')
    main = f"""<section class="section" style="padding-top:64px"><div class="wrap legal">
<article><div class="summary">{t['summary']}</div>{''.join(sections)}</article>
<aside class="toc"><div class="kicker">{t['toc']}</div><nav aria-label="{t['toc']}" class="stack" style="gap:10px">{''.join(toc)}</nav></aside>
</div></section>"""
    return layout(lang, "privacy", t["privacy_title"], t["privacy_desc"], hero, main)


# ----------------------------------------------------------------- generación

PAGES = [("home", page_home), ("guide", page_guide), ("privacy", page_privacy)]


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    shutil.copy(ROOT / "src/style.css", OUT / "assets/style.css")
    shutil.copytree(ROOT / "src/fonts", OUT / "assets/fonts")
    shutil.copytree(ROOT / "src/img", OUT / "assets/img")
    for lang in LANGS:
        for page, fn in PAGES:
            target = OUT / SLUGS[page][lang] / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(fn(lang), encoding="utf-8")
    if RELEASE:
        release = dict(
            RELEASE,
            url=f"https://github.com/{REPO}/releases/download/v{RELEASE['version']}/voice2mail.apk",
        )
        (OUT / "version.json").write_text(
            json.dumps(release, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    # La 404 se sirve en cualquier ruta: sus enlaces relativos pasan a absolutos.
    page404 = re.sub(
        r'(href|src)="(?!https?:|mailto:|#|/)(?:\./)?([^"]*)"', r'\1="/\2"', page_home("es")
    )
    (OUT / "404.html").write_text(page404, encoding="utf-8")
    urls = "".join(
        f"<url><loc>{BASE_URL}/{SLUGS[p][l]}</loc></url>" for p in SLUGS for l in LANGS
    )
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Generadas {len(LANGS) * len(PAGES)} páginas en {OUT}")


if __name__ == "__main__":
    main()
