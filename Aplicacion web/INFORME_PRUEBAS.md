# Registro de verificación técnica del aplicativo

## Comprobación realizada sobre los archivos suministrados
- Se inspeccionó el código Flask, el orden de clases anterior, el preprocesamiento y la implementación Grad-CAM. Se compararon con el código y salidas de los notebooks de consolidación, evaluación final, Grad-CAM y fidelidad.
- Se verificó la estructura del contenedor Keras y su SHA-256. La arquitectura declarada es DenseNet121, con entrada 224×224×3, Rescaling, Normalization, gradcam_features, logits de 6 unidades y probabilidades softmax.
- Se cambió el contrato de la aplicación, manteniendo la estructura y diseño original.
- El archivo del modelo se copió byte a byte.

## Pruebas ejecutadas aquí

| Control | Resultado |
|---|---|
| SHA-256 y configuración interna del archivo Keras | Conforme (inspección de archivo) |
| JPEG 224×224 sin recompresión | Conforme |
| PNG válido convertido a JPEG canónico | Conforme |
| TIFF auténtico, TIFF con extensión PNG/JPEG, nombre TIFF | Conforme |
| Archivos corruptos y extensión incompatible | Conforme |
| Resolución mínima | Conforme |
| Límite de tamaño y multiframe | Conforme |
| Geometría: recorte centrado y letterbox | Conforme |
| Orden de las seis clases mediante probabilidades sintéticas | Conforme |
| Rechazo de vectores de probabilidades inválidos | Conforme |
| Normalización ReLU/max y mapa cero | Conforme |
| Superposición Jet RGB y ausencia de color artificial para mapa cero | Conforme |

Resultado: **12 de 12 pruebas unitarias**. También se comprobó sintaxis Python y JavaScript, y una prueba de interacción JavaScript con DOM y respuesta HTTP simulados (carga, presentación, mapa, limpieza, formato y manejo de error).

## Pendiente de ejecutar en el entorno experimental
TensorFlow y Flask no están instalados en el entorno de revisión; la instalación de TensorFlow CPU 2.17.0 no estuvo disponible en el índice accesible. No se ejecutó el modelo real, tampoco se afirmó equivalencia con el checkpoint archivado ni se inició el servidor. No se dispone de las imágenes/CSV/actas locales de test como archivos independientes. El script `validar_integracion.py` está preparado para comprobar estas evidencias en el equipo del autor.

| Prueba | Estado hasta ejecución local |
|---|---|
| Carga real del modelo y verificación de identidad contra acta | Pendiente |
| Comparación de probabilidades con predicciones test | Pendiente |
| Comparación de mapa nativo con NPZ del notebook | Pendiente |
| Respuestas HTTP reales y formatos | Pendiente |
| Visualización real del aplicativo en navegador | Pendiente |
| Tiempos de respuesta y recuperación | Pendiente |

No se ha realizado despliegue público ni se efectuaron cambios en datasets, modelo entrenado o notebooks anteriores.
