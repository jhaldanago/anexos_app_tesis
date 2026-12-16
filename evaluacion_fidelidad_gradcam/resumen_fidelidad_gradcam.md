# Evaluación de fidelidad de Grad-CAM

## Población
Modelo principal DenseNet121 ajustado, seleccionado por F1-macro de validación. Incluí las 1379 predicciones correctas de 1578 fotografías de test, sin seleccionar por confianza ni por mapas. Excluí los 199 errores exclusivamente de esta evaluación de fidelidad. Las fotografías pertenecen a 1345 grupos; no dispongo de identificadores de pacientes.

| clase | test | aciertos | grupos_aciertos | errores_excluidos |
| --- | --- | --- | --- | --- |
| AgeDegeneration | 64 | 48 | 48 | 16 |
| Cataract | 222 | 198 | 179 | 24 |
| DiabeticRetinopathy | 502 | 465 | 462 | 37 |
| Glaucoma | 286 | 222 | 212 | 64 |
| Healthy | 448 | 403 | 402 | 45 |
| Myopia | 56 | 43 | 42 | 13 |

Calculé todos los mapas con la salida espacial 7×7 y el logit de la clase correcta, y comprobé los 24 mapas de aciertos previamente ilustrados. Utilicé 49 bloques de 32×32, 20 órdenes aleatorios por fotografía y dos sustituciones (desenfoque principal y negro como sensibilidad), con target fijo.

## Resultado principal
- Fotografías: 1379; grupos: 1345.
- AUC Grad-CAM: 0.4104; AUC Random media: 0.4565.
- Diferencia media (Random − Grad-CAM): 0.0461; IC95% bootstrap por grupo [0.0368, 0.0556].
- Wilcoxon unilateral pareado de diferencias medias por grupo: p=1.36943e-25.
- Fracción de fotografías con AUC Grad-CAM menor que Random: 63.31%.
- Diferencia media AOPC (Grad-CAM − Random): 0.0455.
- Diferencia media AUC del logit: 0.5147.

La eliminación dirigida presenta evidencia favorable frente a la aleatoria bajo la perturbación principal, según el contraste por grupo.

## Resultados por clase
| clase_real | n | grupos | auc_gradcam | auc_random | diferencia_media | ic95_inf | ic95_sup | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AgeDegeneration | 48 | 48 | 0.3683 | 0.5454 | 0.1771 | 0.1405 | 0.2137 | 0.0 |
| Cataract | 198 | 179 | 0.7146 | 0.5679 | -0.1467 | -0.1664 | -0.1271 | 1.0 |
| DiabeticRetinopathy | 465 | 462 | 0.5066 | 0.5589 | 0.0523 | 0.0357 | 0.0689 | 0.0 |
| Glaucoma | 222 | 212 | 0.2389 | 0.3749 | 0.136 | 0.1172 | 0.154 | 0.0 |
| Healthy | 403 | 402 | 0.233 | 0.2843 | 0.0514 | 0.0413 | 0.0611 | 0.0 |
| Myopia | 43 | 42 | 0.5643 | 0.7714 | 0.2071 | 0.1506 | 0.266 | 0.0 |
Los contrastes por clase son exploratorios y aplico corrección Holm. La media macro de seis clases se documenta separadamente. Con sustitución por negro, la diferencia media fue -0.0105; no selecciono la sustitución más favorable.

## Alcance
Los resultados son condicionales a aciertos de test; no evalúan los errores, independencia por paciente, localización de lesiones ni rendimiento clínico. La perturbación puede introducir entradas fuera de distribución, efectos de borde y otros confusores. El procedimiento no reentrena, recalibra, corrige etiquetas ni selecciona modelos. En CLAIM 2024 ítem 31 documento parámetros, controles y fidelidad funcional sin afirmar validación anatómica especializada.
