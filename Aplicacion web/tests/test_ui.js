// Prueba de interacción con DOM y red simulados: no ejecuta el modelo.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const {performance} = require("node:perf_hooks");
const base = path.resolve(__dirname,"..");
const html=fs.readFileSync(path.join(base,"templates/index.html"),"utf8");
const order = [...html.matchAll(/filename='js\/([^']+)'/g)].map(m=>m[1]);
assert.deepEqual(order,["main.js","progress.js","upload.js","prediction.js"]);
function element(id) {
  const classes = new Set();
  return {id, classList:{add:x=>classes.add(x),remove:x=>classes.delete(x),contains:x=>classes.has(x)},
    style:{}, disabled:false, textContent:"", innerHTML:"", src:"", value:"", files:[],
    addEventListener(k,fn){this[k]=fn;}, removeAttribute(k){delete this[k];},scrollIntoView(){}};
}
const ids = [...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]);
const el = Object.fromEntries(ids.map(i=>[i,element(i)]));
const alerts=[];
const data = {best_class:"Catarata", best_code:"Cataract", predicted_index:1,
  predictions:[["Catarata",80],["Miopía",4],["Glaucoma",4],["Sano",4],["Retinopatia Diabetica",4],["Degeneracion Macular por Edad",4]].map(([disease,probability])=>({disease,probability})),
  gradcam_positive:true, gradcam_image:"data:image/png;base64,AAA",processed_image:"data:image/png;base64,BBB"};
let response={ok:true,json:async()=>data};
const ctx = vm.createContext({document:{getElementById:i=>el[i]},performance,console:{error(){}},
  alert:m=>alerts.push(m),fetch:async()=>response,
  FormData:class{append(){}},FileReader:class{readAsDataURL(){this.result="data:preview";this.onload();}}});
for(const script of order)vm.runInContext(fs.readFileSync(path.join(base,"static/js",script),"utf8"),ctx);
(async()=>{
  el.imageInput.files=[{name:"test.jpg",size:1024}]; el.imageInput.change();
  assert.equal(el.predictBtn.disabled,false);
  await el.predictBtn.onclick();
  assert.equal(el.bestDiagnosis.textContent,"Catarata");
  assert.equal(el.confidenceValue.textContent,"80.00%");
  assert.equal(el.originalImage.src,data.processed_image);
  assert.equal(el.gradcamImage.src,data.gradcam_image);
  assert.equal(el.results.classList.contains("hidden"),false);
  assert.ok(el.riskBadge.textContent.includes("softmax"));
  el.resetBtn.onclick();
  assert.equal(el.predictBtn.disabled,true);
  assert.equal(el.results.classList.contains("hidden"),true);
  el.imageInput.files=[{name:"retina.tif.png",size:12}];el.imageInput.change();
  assert.equal(el.predictBtn.disabled,true);
  assert.ok(alerts.at(-1).includes("Formato"));
  el.imageInput.files=[{name:"test.jpg",size:1024}];el.imageInput.change();
  response={ok:false,json:async()=>({error:"Imagen corrupta"})};
  await el.predictBtn.onclick();
  assert.equal(alerts.at(-1),"Imagen corrupta");
  assert.equal(el.imageInput.disabled,false);
  assert.equal(el.results.classList.contains("hidden"),true);
  console.log("Prueba UI simulada: carga, clasificación, Grad-CAM, reinicio, TIFF, error y recuperación OK.");
})().catch(e=>{console.error(e);process.exitCode=1});
