"""Pruebas locales del OE5; no entrenan ni modifican los datos.
Uso: python validar_integracion.py --tesis-root "C:\\Users\\Usuario\\Documents\\1 tesis"
"""
import argparse
import base64
import csv
import io
import json
import sys
import time
from pathlib import Path, PurePosixPath
from collections import Counter
from datetime import datetime, timezone

import numpy as np
from PIL import Image
from model.model_loader import MODEL_SHA256, MODEL_PATH, CLASS_CODES, sha256_file, load_model_and_probe

MANIFEST_SHA256 = "3c0e2700bef95818bad245ad82ff498973e80a0dda2a42b406a209de1cce519d"

def check(cond, msg):
    if not cond:
        raise RuntimeError(msg)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def same_hash(path, digest):
    check(path.is_file() and sha256_file(path) == digest, f"Archivo ausente o alterado: {path}")

def unique_by(items, key):
    result = {item[key]: item for item in items}
    check(len(result) == len(items), f"Identificadores duplicados: {key}")
    return result

def safe_path(root, rel):
    q = PurePosixPath(rel)
    check(not q.is_absolute() and ".." not in q.parts and "\\" not in rel, f"Ruta inválida: {rel}")
    p = root.joinpath(*q.parts)
    check(p.resolve().is_relative_to(root.resolve()) and p.is_file(), f"Ruta inaccesible: {p}")
    return p

def png_from_uri(uri):
    check(uri.startswith("data:image/png;base64,"), "Respuesta sin PNG.")
    b = base64.b64decode(uri.split(",",1)[1], validate=True)
    with Image.open(io.BytesIO(b)) as img:
        check(img.format == "PNG" and img.size == (224,224) and img.mode == "RGB", "Imagen de respuesta incorrecta.")
        return np.asarray(img).copy()

def write_csv(path, data):
    fields = list(data[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tesis-root", required=True, type=Path, help="Carpeta que contiene dataset_final y evaluacion_final.")
    parser.add_argument("--por-clase", type=int, default=2, help="Aciertos por clase (orden fijo), más un error por clase.")
    parser.add_argument("--todos", action="store_true", help="Comprueba las 1578 imágenes del test.")
    args = parser.parse_args()
    check(args.por_clase > 0, "--por-clase debe ser positivo.")
    root = args.tesis_root.resolve()
    dataset = root/"dataset_final"
    final = root/"evaluacion_final"
    fid = root/"evaluacion_fidelidad_gradcam"
    manifest = dataset/"registros"/"manifiesto.csv"
    same_hash(manifest, MANIFEST_SHA256)
    same_hash(MODEL_PATH, MODEL_SHA256)
    a = read_json(final/"acta_evaluacion_final.json")
    check(a["estado"] == "evaluacion_finalizada" and a["clases"] == list(CLASS_CODES) and a["manifiesto_sha256"] == MANIFEST_SHA256, "Acta de evaluación incompatible.")
    check(a["modelo_principal"]["sha_modelo"] == MODEL_SHA256 and a["modelo_principal"]["ruta_modelo"] == "entrenamiento_fine_tuning/densenet121/modelo.keras", "El archivo adjunto no es el modelo congelado principal.")
    rp = final/"densenet121"/"resultado.json"
    same_hash(rp, a["resultados_sha256"]["densenet121"])
    result = read_json(rp)
    check(result["sha_modelo"] == MODEL_SHA256 and result["n_test"] == 1578, "Resultado test discordante.")
    pred_path = rp.parent/"predicciones_test.csv"
    same_hash(pred_path, result["evidencias_sha256"]["predicciones_test.csv"])
    p = unique_by(rows(pred_path), "id_imagen")
    test = sorted([r for r in rows(manifest) if r["split"] == "test"], key=lambda r:r["ruta_final"])
    check(len(test) == len(p) == 1578 and set(p) == {r["id_imagen"] for r in test}, "Cobertura de test discordante.")
    for r in test:
        old = p[r["id_imagen"]]
        for k in ("ruta_final","grupo_particion","fuente","clase","codigo_clase"):
            check(r[k] == old[k], "Metadatos discordantes.")
        check(CLASS_CODES[int(r["codigo_clase"])] == r["clase"], "Codificación discordante.")
    check(Counter(r["clase"] for r in test if int(r["codigo_clase"]) == int(p[r["id_imagen"]]["pred_codigo"])) == dict(zip(CLASS_CODES,[48,198,465,222,403,43])), "Aciertos discordantes.")
    maps = {}
    acta_fid = fid/"acta_fidelidad_gradcam.json"
    if acta_fid.is_file():
        af = read_json(acta_fid)
        check(af["estado"] == "evaluacion_fidelidad_finalizada" and af["modelo_principal"]["sha_modelo"] == MODEL_SHA256 and af["n_mapas"] == 1379, "Acta de fidelidad incompatible.")
        case_file = fid/"casos_aciertos_test.csv"
        same_hash(case_file, af["evidencias_sha256"]["casos_aciertos_test.csv"])
        maps = unique_by(rows(case_file), "id_imagen")
        check(len(maps) == 1379, "Casos de fidelidad incompletos.")
    else:
        print("AVISO: falta el acta de cierre de fidelidad; no se verificará la equivalencia de mapas archivados.")
    chosen = test if args.todos else []
    if not args.todos:
        for cl in CLASS_CODES:
            subset = [r for r in test if r["clase"] == cl]
            good = [r for r in subset if r["codigo_clase"] == p[r["id_imagen"]]["pred_codigo"]]
            bad = [r for r in subset if r["codigo_clase"] != p[r["id_imagen"]]["pred_codigo"]]
            chosen.extend(good[:args.por_clase] + bad[:1])
    # Se emplea el endpoint real de Flask, no un predictor paralelo.
    import tensorflow as tf
    from app import app
    model, _ = load_model_and_probe()
    def weights_digest():
        import hashlib
        h=hashlib.sha256()
        for w in model.get_weights():
            h.update(np.ascontiguousarray(w).tobytes())
        return h.hexdigest()
    initial_weights = weights_digest()
    out = Path(__file__).resolve().parent/"pruebas_integracion"
    out.mkdir(exist_ok=True)
    report = []
    tests_formats = []
    with app.test_client() as client:
        for i, r in enumerate(chosen, 1):
            old = p[r["id_imagen"]]
            jpg = safe_path(dataset, r["ruta_final"])
            same_hash(jpg, r["sha_jpeg"])
            expected = np.array([float(old["prob_"+cl]) for cl in CLASS_CODES])
            check(np.isfinite(expected).all() and np.isclose(expected.sum(),1,atol=1e-5), "Probabilidades de referencia inválidas.")
            original = jpg.read_bytes()
            start = time.perf_counter()
            response = client.post("/predict", data={"image": (io.BytesIO(original),jpg.name)})
            wall = time.perf_counter() - start
            status = response.status_code
            data = response.get_json() or {}
            error = ""
            max_diff = ""
            pred_idx = ""
            cam_diff = ""
            cam_check = "no_aplica_error" if r["id_imagen"] not in maps and r["codigo_clase"] != old["pred_codigo"] else "pendiente_acta"
            try:
                check(status == 200, f"HTTP {status}: {data.get('error','')}")
                check(data["model_sha256"] == MODEL_SHA256 and data["preprocessing"] == "jpeg_224_directo", "Identidad o preprocesamiento discordante.")
                returned = sorted(data["predictions"],key=lambda x:x["class_index"])
                check([v["class_code"] for v in returned] == list(CLASS_CODES), "Índices de clases discordantes.")
                got = np.array([v["probability"]/100. for v in returned])
                max_diff = float(np.max(np.abs(got-expected)))
                np.testing.assert_allclose(got,expected,rtol=3e-4,atol=3e-5)
                pred_idx = data["predicted_index"]
                check(pred_idx == int(old["pred_codigo"]) == data["gradcam_target"], "Argmax o target discordante.")
                check(data["best_code"] == CLASS_CODES[pred_idx], "Código de clase discordante.")
                rgb = png_from_uri(data["processed_image"])
                np.testing.assert_array_equal(rgb,tf.io.decode_jpeg(original,channels=3).numpy())
                png_from_uri(data["gradcam_image"])
                cam = np.asarray(data["gradcam_native"],dtype=np.float32)
                check(cam.shape == (7,7) and np.isfinite(cam).all() and (cam>=0).all() and (cam<=1).all(), "Mapa inválido.")
                if r["id_imagen"] in maps:
                    rr = maps[r["id_imagen"]]
                    check(int(rr["codigo_real"]) == pred_idx and rr["sha_jpeg"] == r["sha_jpeg"], "Caso Grad-CAM discordante.")
                    map_rel = f"mapas/{rr['caso']}/mapa.npz"
                    map_path = safe_path(fid,map_rel)
                    rec_path = map_path.with_suffix(".json")
                    same_hash(rec_path, af["evidencias_sha256"][map_rel.replace(".npz",".json")])
                    rec = read_json(rec_path)
                    check(rec["target"] == pred_idx and rec["sha_jpeg"] == r["sha_jpeg"] and rec["firma_protocolo"] == af["firma_protocolo"], "Recibo discordante.")
                    same_hash(map_path,rec["sha_npz"])
                    check(af["evidencias_sha256"][map_rel] == rec["sha_npz"], "Acta y recibo de mapa discordantes.")
                    with np.load(map_path,allow_pickle=False) as z:
                        archived=z["nativo"]
                        cam_diff=float(np.max(np.abs(cam-archived)))
                        np.testing.assert_allclose(cam,archived,rtol=3e-3,atol=3e-4)
                    cam_check="verificado"
            except (RuntimeError, AssertionError, KeyError, ValueError) as e:
                error = str(e).splitlines()[0]
            report.append(dict(id_imagen=r["id_imagen"],clase_real=r["clase"],pred_codigo_archivado=old["pred_codigo"],
               pred_codigo_web=pred_idx,estado="CONFORME" if not error else "NO_CONFORME",http=status,
               diferencia_max_prob=max_diff,verificacion_gradcam=cam_check,diferencia_max_gradcam=cam_diff,
               segundos_endpoint=round(wall,6),segundos_inferencia=round(float(data.get("inference_seconds",0)),6),detalle=error))
            print(f"{i}/{len(chosen)} {r['clase']} {report[-1]['estado']}")
        # Las imágenes sintéticas solo prueban formatos; no son casos clínicos.
        def buf(fmt, size=(224,224)):
            b=io.BytesIO();Image.new("RGB",size,(120,80,50)).save(b,format=fmt);return b.getvalue()
        for label,name,payload,want in [
            ("PNG válido","control.png",buf("PNG"),200),
            ("JPEG válido","control.jpeg",buf("JPEG"),200),
            ("TIFF disfrazado","control.png",buf("TIFF"),400),
            ("Nombre TIFF","control.tiff.png",buf("PNG"),400),
            ("Archivo corrupto","corrupto.jpg",b"\xff\xd8\xfferror",400),
            ("Resolución insuficiente","pequeno.jpg",buf("JPEG",(100,100)),400),
            ("Extensión incompatible","control.bmp",buf("JPEG"),400),
            ("Sin archivo","",b"",400)
        ]:
            response = client.post("/predict",data={"image":(io.BytesIO(payload),name)} if name else {})
            tests_formats.append(dict(prueba=label,http_esperado=want,http_obtenido=response.status_code,
                   estado="CONFORME" if response.status_code==want else "NO_CONFORME"))
        home=client.get("/")
        tests_formats.append(dict(prueba="Página inicial",http_esperado=200,http_obtenido=home.status_code,
                   estado="CONFORME" if home.status_code==200 and b"DenseNet121" in home.data else "NO_CONFORME"))
    check(weights_digest()==initial_weights and sha256_file(MODEL_PATH)==MODEL_SHA256,"Se alteraron los pesos.")
    write_csv(out/"consistencia_predicciones.csv",report)
    write_csv(out/"pruebas_formatos.csv",tests_formats)
    failed=sum(r["estado"]!="CONFORME" for r in report+tests_formats)
    summary=dict(fecha_utc=datetime.now(timezone.utc).isoformat(),modelo_sha256=MODEL_SHA256,manifiesto_sha256=MANIFEST_SHA256,
                 n_test=len(test),n_verificados=len(report),fallos=failed,gradcam_verificados=sum(r["verificacion_gradcam"]=="verificado" for r in report),
                 modo="test_completo" if args.todos else "muestra_determinista_funcional",reentrenamiento=False,
                 segundos_mediana=float(np.median([row["segundos_endpoint"] for row in report])),
                 segundos_p95=float(np.quantile([row["segundos_endpoint"] for row in report],.95)))
    (out/"resumen_integracion.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    return int(failed>0)

if __name__ == "__main__":
    sys.exit(main())
