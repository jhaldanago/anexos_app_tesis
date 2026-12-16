# Aplicativo inteligente de clasificación de enfermedades oculares
## Integración local de DenseNet121 con ajuste fino

Conservo la estructura Flask/HTML/CSS/JavaScript del aplicativo original y los estilos generales. El prototipo está destinado a investigación y demostraciones locales, no a uso clínico ni al diagnóstico de personas. No se ha desplegado ningún servicio público.

### Qué incluye
- `model/modelo.keras`: archivo suministrado por el autor, sin modificar. SHA-256: `2d78aaec876cb5e00becced363d478e6b7d387b3e22a8f9d76c2af15ee490a14`. La comparación con el acta experimental se realizará en la prueba de integración.
- `model/model_loader.py`: carga sin compilación, verificación de huella, capas y dimensiones; una instancia del modelo.
- `model/preprocess.py`: validación de formato, nombre y firma; RGB, orientación EXIF, geometría sin deformación; JPEG canónico 224×224 se conserva exactamente. Para otras imágenes, recorte central si conserva ≥98 % del campo estimado con cobertura ≥12 %, y letterbox en caso contrario, siguiendo la geometría de consolidación; se codifica JPEG con calidad 95 y sin submuestreo. No se reproducen aquí todos los filtros de inclusión de la cohorte ni se verifica clínicamente que una foto sea de fondo de ojo.
- `model/gradcam.py`: la capa `gradcam_features` (7×7) y el logit de la clase predicha son los utilizados en la evaluación de fidelidad. Promedio espacial del gradiente, combinación de activaciones, ReLU, división por máximo positivo o mapa cero, interpolación bilineal. Visualización Jet con mezcla 40 % imagen y 60 % mapa en RGB. Si no hay activación positiva, no coloreo la imagen y aviso; esto no cambia el cálculo del mapa.
- `model/predictor.py`: orden inmutable de clases, probabilidades softmax.
- `app.py`: ruta local, respuesta JSON, imágenes PNG en memoria. No escribo fotografías ni mapas de consultas en carpetas estáticas.
- `validar_integracion.py`: verificación reproducible con evidencias congeladas del experimento; no entrena ni modifica datos.
- `tests/`: controles unitarios y simulación de interfaz.
- `INFORME_PRUEBAS.md`: alcance real de las comprobaciones.

### Ejecutar en Windows (Anaconda)
1. Descomprimir este paquete en una carpeta nueva (mantener el proyecto anterior intacto).
2. Abrir Anaconda Prompt y activar **el mismo entorno Python 3.11** con el que se ejecutaron los notebooks. No actualizar TensorFlow/Keras sin necesidad.
3. Entrar en la carpeta que contiene app.py:
   ```bat
   cd /d "C:\ruta\tesis app"
   python -c "import tensorflow as tf; import keras; print(tf.__version__, keras.__version__)"
   ```
   El entorno de evaluación registró TensorFlow 2.17.0 y Keras 3.4.1. Si falta Flask:
   ```bat
   python -m pip install Flask==3.0.3
   ```
   Para un entorno nuevo de Python 3.11, instalar desde `requirements.txt` (dependencias del entorno experimental más Flask).
4. Ejecutar:
   ```bat
   python app.py
   ```
5. Abrir `http://127.0.0.1:5000` en el navegador. Cargar solo imágenes de investigación apropiadas para demostración.
6. Detener con Ctrl+C en la consola. No activar debug ni cambiar a 0.0.0.0 para la demostración local.

El escudo del encabezado conserva el enlace original a la universidad; si no hay conexión, esa imagen externa puede no aparecer. El resto del aplicativo y la inferencia funcionan localmente.

### Contrato de clases
| Código | Clase experimental | Etiqueta |
|---|---|---|
| 0 | AgeDegeneration | Degeneración macular por edad |
| 1 | Cataract | Catarata |
| 2 | DiabeticRetinopathy | Retinopatía diabética |
| 3 | Glaucoma | Glaucoma |
| 4 | Healthy | Sano |
| 5 | Myopia | Miopía |

La entrada del modelo es RGB float32 de 224×224 en [0,255]; la escala 1/255 y normalización ImageNet están dentro del modelo. No aplicar preprocess_input de ResNet ni dividir otra vez por 255.

### Evidencias y pruebas (OE5)

**No se requieren transferencias del dataset.** El script lee los archivos en la carpeta original de investigación:
```text
1 tesis/
├── dataset_final/
│   ├── registros/manifiesto.csv
│   └── test/<clase>/*.jpg
├── evaluacion_final/
│   ├── acta_evaluacion_final.json
│   └── densenet121/
│       ├── resultado.json
│       └── predicciones_test.csv
└── evaluacion_fidelidad_gradcam/
    ├── acta_fidelidad_gradcam.json
    ├── casos_aciertos_test.csv
    └── mapas/<caso>/mapa.npz y mapa.json
```
La última celda del notebook de fidelidad debe ejecutarse para disponer del acta de cierre. Sin ella, la equivalencia de mapas archivados se marcará pendiente; no se simulará su cumplimiento.

Desde la carpeta del aplicativo, sin necesidad de levantar el servidor:
```bat
python -m unittest discover -s tests -v
python validar_integracion.py --tesis-root "C:\Users\Usuario\Documents\1 tesis"
```
La prueba toma por defecto dos aciertos y un error de cada clase, por orden fijo de rutas, para comprobar equivalencia funcional; los errores solo sirven para verificar que el aplicativo reproduce la predicción, no se incorporan a la evaluación de fidelidad. Comprueba la huella de modelo contra el acta, el manifiesto, las predicciones, las imágenes, los mapas de aciertos disponibles, las seis probabilidades, el argmax, la clase objetivo de Grad-CAM, la geometría y los formatos válidos/inválidos. Para probar todas las imágenes:
```bat
python validar_integracion.py --tesis-root "C:\Users\Usuario\Documents\1 tesis" --todos
```
No repetir Deletion Test: no se aplica ninguna perturbación en este script.

Resultados: `pruebas_integracion/consistencia_predicciones.csv`, `pruebas_integracion/pruebas_formatos.csv` y `pruebas_integracion/resumen_integracion.json`. El indicador de tiempo en la interfaz incluye la comunicación local y el procesamiento. El script registra por separado el tiempo del endpoint y la pasada de inferencia/Grad-CAM. Las tolerancias reproducen el protocolo de fidelidad: probabilidades rtol 3e-4, atol 3e-5; mapa nativo rtol 3e-3, atol 3e-4. No se cambiarán para forzar resultados conformes.

### Alcance y limitaciones
Los porcentajes de softmax no representan precisión diagnóstica ni probabilidades clínicas calibradas. El mapa de calor explica relevancia funcional, no delimita lesiones. No se cuenta con validación externa ni con anotaciones de especialistas para localizar lesiones. La validación de formato y resolución no implica que una imagen sea retiniana, ni comprueba utilidad clínica. Se conserva solamente el modelo suministrado en el paquete; las imágenes y los mapas previos de la carpeta estática original no se trasladan.
