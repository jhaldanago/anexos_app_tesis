/* CARGA DE IMAGEN */

imageInput.addEventListener("change", () => {

    const file = imageInput.files[0];

    if(!file || busy) return;
    resetAll();
    if (/\.tiff?/i.test(file.name) || !/\.(png|jpg|jpeg|jfif)$/i.test(file.name)) { alert("Formato no admitido. Use JPEG o PNG sin TIFF."); return; }
    if (file.size > 20 * 1024 * 1024) { alert("El archivo supera 20 MB."); return; }

    selectedFile = file;

    const reader = new FileReader();

    reader.onload = () => {
        if (selectedFile !== file) return;

        imageData = reader.result;

        imagePreview.src =
        imageData;

        originalImage.src =
        imageData;

        uploadBox.classList.add("hidden");

        previewContainer.classList.remove("hidden");

        predictBtn.disabled = false;

        resetBtn.disabled = false;

        document
            .getElementById("mainContent")
            .scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
    };

    reader.onerror = () => { resetAll(); alert("No se pudo leer el archivo."); };
    reader.readAsDataURL(file);

});