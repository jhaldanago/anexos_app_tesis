# Auditoría final de evidencia — CLAIM 2024

## Control metodológico
Agrupé duplicados y similitudes corroboradas antes de dividir. Verifiqué la exclusividad por grupo y huella y la integridad de 10533 JPEG. La independencia por paciente no puede garantizarse.

## Distribución
| clase | train | valid | test |
| --- | --- | --- | --- |
| AgeDegeneration | 301 | 65 | 64 |
| Cataract | 1034 | 222 | 222 |
| DiabeticRetinopathy | 2343 | 502 | 502 |
| Glaucoma | 1338 | 287 | 286 |
| Healthy | 2095 | 449 | 448 |
| Myopia | 263 | 56 | 56 |

## Concentración por fuente
| clase | total_clase | fuentes_presentes | fuente_dominante | proporcion_maxima | fuente_unica |
| --- | --- | --- | --- | --- | --- |
| AgeDegeneration | 430 | 2 | AMDNet23 | 0.8395 | False |
| Cataract | 1478 | 2 | Eye Diseases Classification | 0.6942 | False |
| DiabeticRetinopathy | 3347 | 4 | Mendeley – Retinal Disease Dataset | 0.4168 | False |
| Glaucoma | 1911 | 2 | Eye Diseases Classification | 0.5165 | False |
| Healthy | 2992 | 4 | Eye Diseases Classification | 0.3586 | False |
| Myopia | 375 | 2 | Mendeley – Retinal Disease Dataset | 0.8 | False |
Los archivos distribucion_clase_fuente_split.csv y concentracion_por_clase_fuente.csv detallan los conteos por partición. La presencia de múltiples repositorios no demuestra independencia de paciente ni que el modelo ignore rasgos de adquisición. Las estimaciones descriptivas por combinación de fuente y clase en test incluyen el soporte real y se almacenan en sensibilidad_clase_fuente_test.csv.

## Resultados de prueba interna
| modelo | accuracy | precision_macro | recall_macro | especificidad_macro | macro_f1 | auc_macro_ovr | log_loss | n_imagenes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| densenet121 | 0.8739 | 0.8518 | 0.8353 | 0.9729 | 0.8429 | 0.9833 | 0.3764 | 1578 |
| resnet50 | 0.8599 | 0.8183 | 0.8503 | 0.9704 | 0.8326 | 0.9823 | 0.4106 | 1578 |
Seleccioné DenseNet121 ajustado por F1-macro de validación antes de acceder a test; ResNet50 ponderado permaneció como referencia. El F1-macro del principal en test fue 0.8429 (IC95% bootstrap agrupado 0.8170–0.8664). La evaluación es por fotografía, interna y no clínica. No reentrené ni cambié umbrales después de test.

## Errores glaucoma–Healthy
| modelo | glaucoma_a_healthy | soporte_glaucoma | tasa_glaucoma_a_healthy | healthy_a_glaucoma |
| --- | --- | --- | --- | --- |
| densenet121 | 42 | 286 | 0.1469 | 35 |
| resnet50 | 33 | 286 | 0.1154 | 43 |
Generé 85 mapas Grad-CAM sobre 50 fotografías distintas; evalué 5 casos de confusión glaucoma→Healthy también con ResNet50, que acertó 1 de esos casos. Los resultados del subconjunto no estiman la sensibilidad general. Los casos ilustrativos abarcaron 3 de 4 fuentes; las fuentes ausentes fueron RFMiD. En algunos mapas se observan activaciones periféricas y en bordes; es una señal exploratoria de posibles características espurias, no prueba de causalidad. Los mapas espaciales de 7×7 se ampliaron y normalizaron individualmente; no validan localización clínica. La evaluación cuantitativa de fidelidad mediante Deletion Test y Random Deletion permanece pendiente. Cuando se ejecute, compararé de forma pareada la caída del puntaje de la clase objetivo bajo perturbaciones de igual extensión, sin volver a seleccionar modelos, y reconoceré que enmascarar puede producir imágenes fuera de distribución. No anticipo la dirección ni magnitud del efecto.

## Seguimiento de reporte
| estado_evidencia | items |
| --- | --- |
| Evidencia técnica disponible | 19 |
| Parcial / limitación | 21 |
| Pendiente documental | 2 |
| No aplica justificado | 2 |
No interpreto estas categorías como porcentaje de cumplimiento oficial. Los campos de página, línea y dictamen requieren cotejo del manuscrito actualizado. La matriz documenta acciones pendientes, incluyendo datos demográficos, licencias/ética, validación externa no realizada, concordancia de anotadores no disponible, financiamiento y uso previsto del prototipo. No afirmo que existan nuevas validaciones o aprobaciones.

Referencia: Tejani et al. (2024), DOI 10.1148/ryai.240300. Checklist oficial: https://rsna.github.io/claim/checklist.html.
