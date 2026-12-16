# Aplicativo Inteligente de Clasificación de Enfermedades Oculares Basado en Aprendizaje Profundo a Partir de Imágenes de Fondo de Ojo

Repositorio de evidencias computacionales de la investigación desarrollada en la Escuela Profesional de Ingeniería de Sistemas de la Universidad Nacional Pedro Ruiz Gallo. Contiene los procedimientos experimentales, registros de auditoría, modelos y recursos de implementación del aplicativo web, organizados conforme a los anexos A–H del informe de tesis.

## 1. Alcance de la investigación

La investigación comprende la consolidación de imágenes retinianas, la comparación de arquitecturas convolucionales mediante transferencia de aprendizaje, la selección y evaluación interna del modelo, el análisis visual y cuantitativo de Grad-CAM y la integración del clasificador en un aplicativo web.

El conjunto consolidado procede de AMDNet23, Eye Diseases Classification, Mendeley – Retinal Disease Dataset y RFMiD. Se contemplan seis categorías: degeneración macular asociada a la edad, catarata, retinopatía diabética, glaucoma, sano y miopía.

| Partición | Fotografías |
|---|---:|
| Entrenamiento | 7 374 |
| Validación | 1 581 |
| Prueba | 1 578 |
| **Total** | **10 533** |

## 2. Índice de anexos y evidencias electrónicas

| Anexo | Procedimiento computacional o código fuente | Registros electrónicos | Objetivo |
|---|---|---|---|
| A. Consolidación y control de calidad del conjunto de datos | [Consolidación](A_consolidacion_dataset.ipynb) | [Registros de consolidación](dataset_final/registros/) | OE1 |
| B. Entrenamiento comparativo de arquitecturas y auditoría de errores | [Entrenamiento backbone](B_entrenamiento_backbone.ipynb) · [Auditoría de errores](B_auditoria_errores_backbone.ipynb) | [Entrenamiento](entrenamiento_backbone/) · [Auditoría](auditoria_errores_backbone/) | OE2 |
| C. Ponderación de clases, ajuste fino y selección del modelo | [Ponderación](C_entrenamiento_ponderacion.ipynb) · [Fine-tuning](C_entrenamiento_fine_tuning.ipynb) | [Ponderación](entrenamiento_ponderacion/) · [Ajuste fino](entrenamiento_fine_tuning/) | OE2 |
| D. Evaluación interna del modelo seleccionado | [Evaluación final](D_evaluacion_final.ipynb) | [Resultados de evaluación](evaluacion_final/) | OE3 |
| E. Implementación y análisis visual de Grad-CAM | [Grad-CAM](E_grad_cam.ipynb) | [Mapas y visualizaciones](grad_cam/) | OE4 |
| F. Evaluación cuantitativa de fidelidad de Grad-CAM | [Evaluación de fidelidad](F_evaluacion_fidelidad_gradcam.ipynb) | [Registros de fidelidad](evaluacion_fidelidad_gradcam/) | OE4 |
| G. Implementación del aplicativo web y pruebas funcionales | [Código del aplicativo](Aplicacion%20web/) | [Recursos de implementación y pruebas](Aplicacion%20web/) | OE5 |
| H. Auditoría y seguimiento metodológico mediante CLAIM 2024 | [Auditoría](H_auditoria_final_CLAIM_2024.ipynb) · [Cierre metodológico](cierre_claim_2024.ipynb) | [Auditoría](auditoria_final_claim/) · [Cierre CLAIM](cierre_claim_2024/) | Transversal |

## 3. Resultados experimentales

### Selección y evaluación interna

Se compararon ResNet50, MobileNetV2, DenseNet121 e InceptionV3 con extractores convolucionales congelados. Se evaluaron posteriormente la ponderación de clases y el ajuste fino de DenseNet121 y ResNet50. El criterio principal de selección fue el F1-macro en validación, antes de acceder al conjunto de prueba.

| Modelo | Rol | Accuracy en test | F1-macro en test | AUC macro OvR |
|---|---|---:|---:|---:|
| DenseNet121 con ajuste fino | Principal | 87,39 % | 0,8429 | 0,9833 |
| ResNet50 con cabeza ponderada | Referencia secundaria | 85,99 % | 0,8326 | 0,9823 |

DenseNet121 obtuvo 1 379 clasificaciones correctas de 1 578 fotografías de prueba. Estos resultados corresponden a evaluación interna, no a una validación clínica externa.

### Interpretabilidad y fidelidad de Grad-CAM

El análisis visual documentó 50 fotografías seleccionadas, 85 mapas de activación y 55 visualizaciones. La evaluación cuantitativa de fidelidad incluyó las 1 379 fotografías correctamente clasificadas por DenseNet121, correspondientes a 1 345 grupos de partición.

| Operador de perturbación | Diferencia media AUC Random − AUC Grad-CAM |
|---|---:|
| Desenfoque (condición principal) | +0,046108 |
| Sustitución por negro (sensibilidad) | −0,010522 |

La evidencia favorable de la condición principal se observó en cinco de las seis clases tras el ajuste de Holm. Catarata presentó un resultado desfavorable. La interpretación de fidelidad depende del operador utilizado y no acredita localización clínica de lesiones.

### Integración del aplicativo web

| Verificación local | Resultado |
|---|---:|
| Concordancia de predicciones con el modelo experimental | 1 578/1 578 |
| Verificación de mapas Grad-CAM correspondientes a aciertos | 1 379/1 379 |
| Pruebas funcionales del backend conformes | 9/9 |
| Mediana del tiempo de respuesta | 1,0020 s |
| Percentil 95 del tiempo de respuesta | 2,1851 s |

La concordancia mide equivalencia de implementación, no exactitud diagnóstica. Los tiempos corresponden al cliente de pruebas de Flask en el entorno local.

### Seguimiento metodológico CLAIM 2024

| Estado interno de evidencia | Auditoría anterior | Cierre |
|---|---:|---:|
| Evidencia técnica disponible | 19 | 23 |
| Parcial / limitación | 21 | 18 |
| Pendiente documental | 2 | 1 |
| No aplica justificado | 2 | 2 |
| **Total** | **44** | **44** |

Los estados representan un seguimiento documental interno; no constituyen una puntuación oficial, certificación CLAIM ni revisión editorial definitiva del manuscrito.

## 4. Consulta y reproducción

Los notebooks conservan las salidas experimentales archivadas. La secuencia de trabajo comprende la consolidación (A), entrenamiento y auditoría (B), ponderación y ajuste fino (C), evaluación final (D), análisis visual (E), fidelidad (F), integración web (G) y seguimiento metodológico (H). El notebook de auditoría H conserva el estado histórico anterior a las pruebas complementarias de F y G, posteriormente incorporadas al cierre CLAIM.

Los notebooks pueden consultarse sin ejecutar las celdas. Si GitHub no representa una salida de gran tamaño, el archivo puede descargarse y abrirse localmente en Jupyter. Para recuperar los artefactos administrados por Git LFS:

```bash
git clone https://github.com/jhaldanago/anexos_app_tesis.git
cd anexos_app_tesis
git lfs pull
```

La reproducción computacional requiere los datos originales, las dependencias y versiones documentadas en los protocolos, las rutas de trabajo y los archivos antecedentes de cada etapa. La ubicación de publicación puede diferir de las rutas locales del experimento; en particular, el cierre CLAIM admite `RUTA_PRUEBAS_WEB` para localizar las pruebas del aplicativo. El repositorio es un archivo documental y no garantiza ejecución inmediata sin configurar el entorno.

Las correcciones editoriales de Markdown y comentarios no implican una nueva ejecución. Las actas, métricas y huellas registradas corresponden a las ejecuciones originales. Una modificación de comentarios puede cambiar una firma calculada sobre el código fuente, aunque se conserve su lógica.

## 5. Disponibilidad de datos y limitaciones

Las fotografías y etiquetas originales provienen de repositorios de terceros y están sujetas a sus propias licencias y condiciones de uso. La disponibilidad pública del código y los registros no implica autorización para redistribuir las imágenes o reutilizar materiales de terceros sin verificar sus permisos.

La independencia por paciente no pudo acreditarse para todas las fuentes. El conjunto de prueba corresponde a una evaluación interna; no se dispone de validación clínica externa ni de anotaciones anatómicas especializadas para validar la localización de lesiones mediante Grad-CAM. El aplicativo tiene fines académicos y no sustituye la evaluación de un profesional de la salud.

## 6. Referencia metodológica

Tejani, A. S., et al. (2024). *Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 Update*. Radiology: Artificial Intelligence, 6(4), e240300. [DOI](https://doi.org/10.1148/ryai.240300) · [Lista de verificación](https://rsna.github.io/claim/checklist.html).

## 7. Citación de las evidencias

Los registros electrónicos se identifican mediante su anexo, nombre de archivo y versión del repositorio. Los enlaces permanentes incluidos en el informe de tesis deberán apuntar a un commit específico, de modo que las modificaciones posteriores de la rama principal no alteren la versión documental citada.
