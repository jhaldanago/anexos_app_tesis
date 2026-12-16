/* PREDICCION IA */

predictBtn.onclick = async () => {

    if(!selectedFile || busy) return;
    busy = true;
    clearBtn.disabled = true;
    resetBtn.disabled = true;
    imageInput.disabled = true;
    resultsBox.classList.add("hidden");
    emptyState.classList.remove("hidden");

    predictBtn.disabled = true;

    predictText.textContent =
    "Analizando...";

    startProgress();

    const startTime =
    performance.now();

    const formData =
    new FormData();

    formData.append(
        "image",
        selectedFile
    );

    try{

        const response =
        await fetch("/predict",{

            method:"POST",

            body:formData
        });

        const data =
        await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Error en servidor"
            );
        }

        renderResults(data);

        const endTime =
        performance.now();

        const seconds =
        ((endTime - startTime)/1000)
        .toFixed(2);

        inferenceTime.textContent =
        `${seconds} s`;

    }

    catch(error){

        console.error(error);

        alert(error.message || "Error al procesar imagen.");
    }

    finally{

        stopProgress();

        predictText.textContent =
        "Clasificar imagen";

        busy = false;
        imageInput.disabled = false;
        clearBtn.disabled = false;
        resetBtn.disabled = !selectedFile;
        predictBtn.disabled = !selectedFile;
    }
};

/* RENDER RESULTADOS */
const diseaseDescriptions = {

    "Degeneracion Macular por Edad": {
        description:
            "Es una enfermedad ocular que afecta la mácula, la zona central de la retina responsable de la visión detallada.",

        features: [
            "Pérdida progresiva de la visión central",
            "Dificultad para leer o reconocer rostros",
            "Distorsión de líneas rectas"
        ]
    },

    "Miopía": {
        description:
            "Trastorno refractivo que provoca visión borrosa de objetos lejanos debido a que la imagen se enfoca delante de la retina.",

        features: [
            "Visión borrosa a distancia",
            "Necesidad de entrecerrar los ojos",
            "Fatiga visual frecuente"
        ]
    },

    "Catarata": {
        description:
            "Opacidad progresiva del cristalino que reduce la calidad visual y dificulta la entrada adecuada de luz al ojo.",

        features: [
            "Visión nublada",
            "Sensibilidad a la luz",
            "Dificultad para ver de noche"
        ]
    },

    "Retinopatia Diabetica": {
        description:
            "Complicación de la diabetes que afecta los vasos sanguíneos de la retina y puede provocar pérdida visual.",

        features: [
            "Manchas o puntos flotantes",
            "Visión borrosa",
            "Pérdida progresiva de la visión"
        ]
    },

    "Glaucoma": {
        description:
            "Grupo de enfermedades que dañan el nervio óptico, generalmente asociadas a presión intraocular elevada.",

        features: [
            "Pérdida gradual del campo visual",
            "Daño irreversible del nervio óptico",
            "Puede no presentar síntomas iniciales"
        ]
    },

    "Sano": {
        description:
            "La clase predicha es Healthy (sano) dentro de las seis categorías modeladas. Esto no descarta enfermedades oculares.",

        features: [
            "Categoría de referencia del conjunto de datos",
            "No equivale a una evaluación clínica",
            "No confirma ausencia de enfermedad"
        ]
    }

};


function renderResults(data){

    predictionsDiv.innerHTML = "";

    const sorted =
    [...data.predictions]
    .sort(
        (a,b)=>
        b.probability -
        a.probability
    );

    sorted.forEach(item => {

        predictionsDiv.innerHTML += `

        <div class="result-item">

            <div class="result-header">

                <span>
                    ${item.disease}
                </span>

                <strong>
                    ${item.probability.toFixed(2)}%
                </strong>

            </div>

            <div class="bar-bg">

                <div
                    class="bar-fill"
                    style="width:${item.probability}%">
                </div>

            </div>

        </div>

        `;
    });

    bestDiagnosis.textContent =
    data.best_class;

    const diseaseInfo =
    document.getElementById(
        "diseaseInfo"
    );

    const info =
    diseaseDescriptions[
        data.best_class
    ];

    if(info){

        diseaseInfo.innerHTML = `

            <div class="diagnosis-card">

                <!-- <h3>
                    ${data.best_class}
                </h3> -->

                <p>
                    ${info.description}
                </p>

                <h4>
                    Características principales
                </h4>
                <h2></h2>
                <ul>
                    ${info.features
                        .map(
                            feature =>
                            `<li>${feature}</li>`
                        )
                        .join("")
                    }
                </ul>

                <div class="medical-disclaimer">

                    <strong>
                        Aviso importante:
                    </strong>

                    Esta clasificación ha sido generada mediante un modelo de Inteligencia Artificial a partir de la imagen analizada. Este prototipo se limita a seis clases de investigación, no cuenta con validación clínica externa y no debe utilizarse para diagnóstico ni decisiones médicas. Los mapas muestran relevancia funcional, no lesiones confirmadas.

                </div>

            </div>

        `;
    }

    confidenceValue.textContent =
    sorted[0].probability.toFixed(2)
    + "%";

    gradcamImage.src = data.gradcam_image;
    originalImage.src = data.processed_image;
    document.getElementById("mapStatus").textContent = data.gradcam_positive ? "Azul: menor contribución positiva relativa; rojo: mayor. No delimita lesiones." : "Sin activación positiva para esta clase; se conserva la imagen sin superposición.";

    emptyState.classList.add(
        "hidden"
    );

    resultsBox.classList.remove(
        "hidden"
    );

    riskBadge.className = "risk-badge";
    riskBadge.textContent = "Puntuación softmax (sin calibración clínica)";
}

