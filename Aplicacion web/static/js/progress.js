/* Indicador de actividad, sin porcentajes de avance ficticios. */
function startProgress(){
    progress.classList.remove("hidden");
    progressBar.classList.add("indeterminate");
}
function stopProgress(){
    progressBar.classList.remove("indeterminate");
    progressBar.style.width = "0%";
    progress.classList.add("hidden");
}
