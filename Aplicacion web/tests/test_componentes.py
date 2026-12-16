import io
import unittest
import zipfile
import json
import numpy as np
from PIL import Image
from model.preprocess import prepare_jpeg, validate_and_open, standardize_geometry
from model.model_loader import MODEL_PATH, MODEL_SHA256, CLASS_CODES, CLASS_LABELS, sha256_file
from model.gradcam import normalize_map, create_gradcam_image
from model.predictor import format_predictions

def image_bytes(image=None, fmt="JPEG"):
    b = io.BytesIO()
    (image or Image.new("RGB", (224,224), (150,100,50))).save(b, format=fmt)
    return b.getvalue()

class ComponentTests(unittest.TestCase):
    def test_model_artifact(self):
        self.assertEqual(sha256_file(MODEL_PATH), MODEL_SHA256)
        with zipfile.ZipFile(MODEL_PATH) as z:
            cfg = json.loads(z.read("config.json"))["config"]
            layers = {l["config"]["name"]: l for l in cfg["layers"]}
            self.assertEqual(layers["retina_rgb"]["config"]["batch_shape"], [None,224,224,3])
            self.assertAlmostEqual(layers["imagenet_escala_rgb"]["config"]["scale"], 1/255)
            self.assertEqual(layers["logits"]["config"]["units"], 6)
            self.assertEqual(layers["probabilidades"]["config"]["activation"], "softmax")
            self.assertIn("gradcam_features", layers)
            self.assertIn("densenet121", layers)
    def test_jpeg_direct_no_reencode(self):
        src = image_bytes()
        dst, method = prepare_jpeg(src, "test.jpg")
        self.assertEqual(dst, src)
        self.assertEqual(method, "jpeg_224_directo")
    def test_png(self):
        out, method = prepare_jpeg(image_bytes(fmt="PNG"), "test.png")
        self.assertIn(method, ("center_crop", "letterbox"))
        with Image.open(io.BytesIO(out)) as i:
            self.assertEqual((i.format, i.size, i.mode), ("JPEG",(224,224),"RGB"))
    def test_true_tiff_and_disguises(self):
        tiff = image_bytes(fmt="TIFF")
        for name, data in [("x.tiff",tiff),("x.png",tiff),("x.jpg",tiff),("x.tif.png",image_bytes(fmt="PNG"))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                prepare_jpeg(data, name)
    def test_invalid_file(self):
        for name,data in [("x.png",b"not an image"),("x.jpeg",b"\xff\xd8\xffbad"),("x.jpg",image_bytes(fmt="PNG")),("x.png",b""),("x.bmp",image_bytes())]:
            with self.subTest(name=name),self.assertRaises(ValueError):
                prepare_jpeg(data,name)
    def test_minimum_size(self):
        with self.assertRaises(ValueError):
            prepare_jpeg(image_bytes(Image.new("RGB",(223,300))),"small.jpg")
    def test_oversize_and_multiframe(self):
        with self.assertRaises(ValueError):
            prepare_jpeg(b"x"*(20*1024*1024+1),"large.jpg")
        b=io.BytesIO();a=Image.new("RGB",(224,224),"red")
        a.save(b,format="PNG",save_all=True,append_images=[Image.new("RGB",(224,224),"blue")])
        with self.assertRaises(ValueError):prepare_jpeg(b.getvalue(),"animated.png")
    def test_geometry_both_paths(self):
        centered=Image.new("RGB",(400,240),"black");centered.paste((150,100,50),(90,10,310,230))
        crop, meth=standardize_geometry(centered)
        self.assertEqual(meth,"center_crop");self.assertEqual(crop.size,(224,224))
        full=Image.new("RGB",(400,240),(150,100,50))
        padded,meth=standardize_geometry(full)
        self.assertEqual(meth,"letterbox");self.assertEqual(padded.getpixel((0,0)),(0,0,0))
    def test_order_all_six_classes(self):
        self.assertEqual(CLASS_CODES, ("AgeDegeneration","Cataract","DiabeticRetinopathy","Glaucoma","Healthy","Myopia"))
        for i in range(6):
            p=np.full(6,.02);p[i]=.90
            data=format_predictions(p)
            self.assertEqual(data["predicted_code"],CLASS_CODES[i])
            self.assertEqual(data["predicted_class"],CLASS_LABELS[i])
            self.assertEqual(data["results"][0]["class_index"],i)
            self.assertAlmostEqual(sum(r["probability"] for r in data["results"]),100)
    def test_bad_probabilities(self):
        for p in [np.ones(6),np.full(6,np.nan),np.ones(5)]:
            with self.assertRaises(RuntimeError):format_predictions(p)
    def test_gradcam_normalization(self):
        raw=np.full((7,7),-1.0);raw[1,1]=2.;raw[2,1]=1.
        n=normalize_map(raw)
        self.assertEqual(n[1,1],1);self.assertEqual(n[2,1],.5);self.assertEqual(n[0,0],0)
        self.assertFalse(normalize_map(-np.ones((7,7))).any())
    def test_gradcam_overlay(self):
        img=np.full((224,224,3),100,dtype=np.uint8)
        np.testing.assert_array_equal(create_gradcam_image(img,np.zeros((224,224))),img)
        h=np.zeros((224,224));h[:,112:]=1
        o=create_gradcam_image(img,h)
        self.assertGreater(o[10,10,2],o[10,10,0])  # azul: baja relevancia
        self.assertGreater(o[10,200,0],o[10,200,2])  # rojo: alta relevancia
        self.assertEqual(o.shape,img.shape)

if __name__ == "__main__":
    unittest.main()
