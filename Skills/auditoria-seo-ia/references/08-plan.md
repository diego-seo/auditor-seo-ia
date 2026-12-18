# Fase 8 — El plan: qué arreglar primero

Una auditoría deja una lista larga, y una lista larga no es el objetivo: el objetivo es que el sitio traiga clientes. Donde se tuerce casi toda auditoría es en entregar una pila de problemas sin orden, muchos irrelevantes. **El orden de las correcciones pesa tanto como las correcciones.**

## El orden (siempre este)

1. **Acceso.** Si Google y la IA no pueden llegar a las páginas o leerlas, nada más importa. (Fase 2 y lo bloqueante de la fase 3: bots bloqueados, money pages no indexadas, contenido invisible sin JavaScript, errores 5xx/429, bucles de redirección en páginas importantes.)
2. **Money pages.** Que exista una para cada término de dinero y que responda las preguntas reales de los compradores. (Fases 1 y 6: páginas que faltan, sobre todo comparativas y precios; preguntas sin responder; canibalización; CTR bajo.)
3. **Enfoque y confianza.** Limpiar lo que enturbia el tema central y conseguir menciones y enlaces en los sitios en los que la IA ya confía. (Fases 4 y 7: Mention Gap, enlaces de confianza de competidores, `sameAs`, posts fuera de tema, enlazado hacia money pages.)
4. **Contenido de apoyo.** Solo entonces, contenido de apoyo, **un clúster a la vez**, empezando por los temas más cercanos a los ingresos.

## Cómo escribir cada punto del plan

Cada acción lleva:

- **Qué hacer**, en una frase clara para quien lo va a ejecutar (dueño, redactor o desarrollador).
- **Dónde:** URLs concretas.
- **Por qué:** qué impide hoy (encontrar, leer, confiar o elegir) y la evidencia (dato de la fase, captura, fuente).
- **Quién:** desarrollador, contenido, dueño del negocio, relaciones públicas.
- **Esfuerzo:** bajo / medio / alto.

Dentro de cada bloque, ordena por impacto en las money pages y, a igualdad, por menor esfuerzo.

## Sobre el contenido de apoyo

Cada artículo debe responder: **¿qué dice que no diga nadie más?** Google patentó un sistema para puntuar documentos según cuánta información nueva aportan frente a lo que el usuario ya vio. Si un artículo repite lo de los cinco primeros resultados, no hay motivo para elegirlo.

Sugiere **adiciones de alto esfuerzo** que un competidor no pueda copiar con un modelo de lenguaje en diez minutos: datos internos, un estudio propio, la entrevista a un experto, casos reales, visuales trabajados. El agente no redacta los artículos (es un auditor): propone el tema, la pregunta que responde, el ángulo diferencial y a qué money page enlaza.

El siguiente paso natural (planificar clústeres y calendario editorial) queda **fuera de la auditoría**: se menciona como recomendación final.

## En el informe

El informe se construye rellenando `informe/informe.json` (formato en `Paneles/LEEME.md`) y ejecutando `scripts/generar_informe.py` con `--pdf`.


- El plan va **al principio**, antes del detalle por fases.
- Un resumen ejecutivo de 5–7 líneas: estado de acceso, estado de las money pages, visibilidad en IA (tasa de mención por motor) y las 3 acciones más importantes.
- Secciones de "sin datos": qué no se pudo comprobar, por qué y qué acceso haría falta.
- Nada de mitología SEO ni listas de 200 ítems: lo que Google, OpenAI, Anthropic y Microsoft han declarado, patentado o se ha medido, ordenado para aplicarse de arriba abajo.
