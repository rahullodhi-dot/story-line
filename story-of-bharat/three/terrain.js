// Cinematic 3D relief map (Web-Mercator DEM + Blue Marble colour). window.setup(cfg) / window.renderAt(t).
import * as THREE from 'three';

const W = 1920, H = 1080, D2R = Math.PI / 180;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.005, 50);
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const merc = lat => Math.log(Math.tan(Math.PI / 4 + lat * D2R / 2));

let meta, PW = 2, PH, EX, demData, demW, demH;
const toPlane = (lon, lat) => {
  const u = (lon - meta.lon0) / (meta.lon1 - meta.lon0);
  const v = (merc(lat) - merc(meta.lat0)) / (merc(meta.lat1) - merc(meta.lat0));
  return [(u - 0.5) * PW, -(v - 0.5) * PH, u, v];
};
const elevAt = (lon, lat) => {
  const [, , u, v] = toPlane(lon, lat);
  const x = Math.min(demW - 1, Math.max(0, Math.round(u * (demW - 1)))), y = Math.min(demH - 1, Math.max(0, Math.round((1 - v) * (demH - 1))));
  const i = (y * demW + x) * 4; return demData[i] * 256 + demData[i + 1] + demData[i + 2] / 256 - 32768;
};
const P3 = (lon, lat, lift = 0) => { const [x, z] = toPlane(lon, lat); return new THREE.Vector3(x, Math.max(0, elevAt(lon, lat)) * EX + lift, z); };

const NOISE = `
float hash(vec3 p){ p = fract(p*0.3183099+.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vnoise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=0.5, s=0.0; for(int i=0;i<5;i++){ s+=a*vnoise(p); p*=2.03; a*=0.5; } return s; }`;

const mat = new THREE.ShaderMaterial({
  uniforms: {
    dem: { value: null }, color: { value: null }, exag: { value: 1 }, texel: { value: new THREE.Vector2() },
    bbox: { value: new THREE.Vector4() }, mbox: { value: new THREE.Vector2() }, sun: { value: new THREE.Vector3(-0.6, 0.7, -0.4).normalize() },
    time: { value: 0 }, wash: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, washC: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },
    sepia: { value: 0.0 },
  },
  vertexShader: `uniform sampler2D dem; uniform float exag; varying vec2 vUv; varying vec3 vW;
    float el(vec2 uv){ vec3 c=texture2D(dem,uv).rgb*255.0; return c.r*256.0+c.g+c.b/256.0-32768.0; }
    void main(){ vUv=uv; vec3 p=position; p.y+=max(el(uv),0.0)*exag; vec4 w=modelMatrix*vec4(p,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: NOISE + `uniform sampler2D dem; uniform sampler2D color; uniform float exag; uniform vec2 texel; uniform vec4 bbox; uniform vec2 mbox;
    uniform vec3 sun; uniform float time; uniform vec4 wash[4]; uniform vec4 washC[4]; uniform float sepia;
    varying vec2 vUv; varying vec3 vW;
    float el(vec2 uv){ vec3 c=texture2D(dem,uv).rgb*255.0; return c.r*256.0+c.g+c.b/256.0-32768.0; }
    void main(){
      float e=el(vUv);
      float ex=el(vUv+vec2(texel.x,0.0))-el(vUv-vec2(texel.x,0.0)), ez=el(vUv+vec2(0.0,texel.y))-el(vUv-vec2(0.0,texel.y));
      float k=exag*3.0; vec3 n=normalize(vec3(-ex*k/(2.0*texel.x*2.0), 1.0, ez*k/(2.0*texel.y*2.0)*0.5));
      // geographic colour from Blue Marble (equirect) using mercator->lat
      float m=mix(mbox.x,mbox.y,vUv.y); float lat=degrees(2.0*atan(exp(m))-1.5707963);
      float lon=mix(bbox.x,bbox.z,vUv.x);
      vec3 bm=texture2D(color,vec2((lon+180.0)/360.0,(lat+90.0)/180.0)).rgb;
      vec3 col;
      if(e<=0.0){
        float d=clamp(-e/4500.0,0.0,1.0);
        col=mix(vec3(0.20,0.47,0.58),vec3(0.03,0.10,0.24),pow(d,0.55));
        col+=vec3(0.03)*fbm(vec3(vUv*60.0,time*0.15));
      } else {
        col=pow(bm,vec3(1.1))*1.12;
        float snow=smoothstep(4300.0,5600.0,e+fbm(vec3(vUv*90.0,1.0))*600.0);
        col=mix(col,vec3(0.93,0.94,0.97),snow);
        float shade=clamp(dot(n,sun),0.0,1.0); col*=0.42+0.85*shade;
        float coast=1.0-smoothstep(0.0,40.0,e); col=mix(col,col*1.08+vec3(0.03,0.03,0.0),coast*0.4);
      }
      for(int i=0;i<4;i++){ if(washC[i].a<=0.001) continue;
        float d=length((vW.xz-wash[i].xy)/vec2(1.0,1.0));
        float a=(1.0-smoothstep(wash[i].z*0.6,wash[i].z,d))*washC[i].a*(0.6+0.4*fbm(vec3(vW.xz*14.0,time*0.2)));
        col=mix(col,washC[i].rgb*(0.55+0.45*clamp(dot(n,sun),0.0,1.0)),clamp(a,0.0,0.9)); }
      float g=dot(col,vec3(0.299,0.587,0.114)); col=mix(col,vec3(g)*vec3(1.08,0.95,0.78),sepia);
      gl_FragColor=vec4(col,1.0);
    }`,
});

let ground, arcs = [], markers = [], rivers = [], labels = [], keys = [], cfg;
const tex = url => new THREE.TextureLoader().loadAsync(url);
function glowTex(r, g, b) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.2, `rgba(${r},${g},${b},0.95)`);
  gr.addColorStop(0.55, `rgba(${r},${g},${b},0.22)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
function tube(pts, w, color, op, add) {
  const curve = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.TubeGeometry(curve, Math.max(pts.length * 3, 40), w, 8, false);
  const m = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: op, depthWrite: false,
    blending: add ? THREE.AdditiveBlending : THREE.NormalBlending });
  const mesh = new THREE.Mesh(g, m); scene.add(mesh); return { mesh, curve };
}
function dense(path, n, lift, arch = 0) {
  const out = [];
  for (let s = 0; s < path.length - 1; s++) for (let i = 0; i < n; i++) {
    const u = i / n, la = path[s][0] + (path[s + 1][0] - path[s][0]) * u, lo = path[s][1] + (path[s + 1][1] - path[s][1]) * u;
    out.push([la, lo]);
  }
  out.push(path[path.length - 1]);
  return out.map(([la, lo], i) => P3(lo, la, lift + arch * Math.sin(Math.PI * i / (out.length - 1))));
}

window.setup = async (c) => {
  cfg = c;
  meta = await (await fetch(`/assets/dem_${c.dem}.json`)).json();
  PH = PW * (merc(meta.lat1) - merc(meta.lat0)) / ((meta.lon1 - meta.lon0) * D2R);
  EX = (c.exag ?? 30) * PW / ((meta.lon1 - meta.lon0) * D2R * 6371000);
  const img = new Image(); img.src = `/assets/dem_${c.dem}.png`; await img.decode();
  const cv = document.createElement('canvas'); cv.width = demW = img.width; cv.height = demH = img.height;
  const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0); demData = cx.getImageData(0, 0, demW, demH).data;
  const dem = await tex(`/assets/dem_${c.dem}.png`); dem.minFilter = dem.magFilter = THREE.NearestFilter; dem.colorSpace = THREE.NoColorSpace; dem.generateMipmaps = false;
  const col = await tex('/assets/earth_day.jpg'); col.colorSpace = THREE.NoColorSpace; col.anisotropy = 8;
  Object.assign(mat.uniforms, {});
  mat.uniforms.dem.value = dem; mat.uniforms.color.value = col; mat.uniforms.exag.value = EX;
  mat.uniforms.texel.value.set(1 / demW, 1 / demH);
  mat.uniforms.bbox.value.set(meta.lon0, meta.lat0, meta.lon1, meta.lat1); mat.uniforms.mbox.value.set(merc(meta.lat0), merc(meta.lat1));
  mat.uniforms.sepia.value = c.sepia ?? 0.0;
  const geo = new THREE.PlaneGeometry(PW, PH, 900, Math.round(900 * PH / PW)); geo.rotateX(-Math.PI / 2);
  ground = new THREE.Mesh(geo, mat); scene.add(ground);
  scene.background = new THREE.Color(c.bg || '#05070c');
  scene.fog = new THREE.FogExp2(c.bg || '#05070c', c.fog ?? 0.35);
  for (const r of c.rivers || []) {
    const pts = dense(r.path, 6, 0.0015);
    rivers.push({ r, ...tube(pts, r.width ?? 0.0022, new THREE.Color(r.color || '#7ec8ff'), 0.95, false) });
  }
  for (const a of c.arcs || []) {
    const pts = dense(a.path, 10, 0.003, a.arch ?? 0.03);
    const core = tube(pts, a.width ?? 0.0035, new THREE.Color(a.color || '#ffa040'), 1, false);
    const glow = tube(pts, (a.width ?? 0.0035) * 3, new THREE.Color(a.color || '#ffa040'), 0.35, true);
    const head = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(255, 170, 80), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    head.scale.setScalar(0.05); scene.add(head);
    arcs.push({ a, core, glow, head });
  }
  for (const m of c.markers || []) {
    const rgb = new THREE.Color(m.color || '#ff5a3c');
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(rgb.r * 255 | 0, rgb.g * 255 | 0, rgb.b * 255 | 0), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    const base = P3(m.lon, m.lat, 0.004); s.position.copy(base); scene.add(s);
    const beamH = m.beam ?? 0.12;
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0035, beamH, 12, 1, true),
      new THREE.MeshBasicMaterial({ color: rgb, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }));
    beam.position.copy(base).add(new THREE.Vector3(0, beamH / 2, 0)); scene.add(beam);
    markers.push({ m, s, beam });
  }
  labels = (c.labels || []).map(l => ({ id: l.id, v: P3(l.lon, l.lat, 0.01) }));
  keys = c.camera;
  return `dem ${demW}x${demH} plane ${PW.toFixed(2)}x${PH.toFixed(2)} exag ${EX.toExponential(2)}`;
};

function camAt(t) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const A = keys[i], B = keys[Math.min(i + 1, keys.length - 1)];
  const k = B.t > A.t ? ease((t - A.t) / (B.t - A.t)) : 0, L = (a, b) => a + (b - a) * k;
  return { lon: L(A.lon, B.lon), lat: L(A.lat, B.lat), dist: L(A.dist, B.dist), tilt: L(A.tilt ?? 45, B.tilt ?? 45), head: L(A.head ?? 0, B.head ?? 0) };
}

window.renderAt = (t) => {
  const c = camAt(t);
  const [tx, tz] = toPlane(c.lon, c.lat);
  const target = new THREE.Vector3(tx, 0, tz);
  const tl = c.tilt * D2R, hd = c.head * D2R;
  camera.position.set(tx + Math.sin(tl) * Math.sin(hd) * c.dist, Math.cos(tl) * c.dist, tz + Math.sin(tl) * Math.cos(hd) * c.dist);
  camera.lookAt(target); camera.updateMatrixWorld();
  mat.uniforms.time.value = t;
  const ws = cfg.wash || [];
  for (let i = 0; i < 4; i++) {
    const w = ws[i]; if (!w) { mat.uniforms.washC.value[i].w = 0; continue; }
    const k = ease((t - w.t0) / (w.t1 - w.t0)); const [x, z] = toPlane(w.lon, w.lat);
    mat.uniforms.wash.value[i].set(x, z, (w.r0 + (w.r1 - w.r0) * k), 0);
    const col = new THREE.Color(w.color || '#5c5650');
    mat.uniforms.washC.value[i].set(col.r, col.g, col.b, t < w.t0 ? 0 : (w.alpha ?? 0.8) * (w.out ? 1 - ease((t - w.out) / 1.5) : 1));
  }
  for (const R of rivers) {
    const p = R.r.t0 === undefined ? 1 : ease((t - R.r.t0) / ((R.r.t1 ?? R.r.t0 + 2) - R.r.t0));
    const n = R.mesh.geometry.index.count; R.mesh.geometry.setDrawRange(0, Math.floor(n * p / 3) * 3); R.mesh.visible = p > 0;
  }
  for (const A of arcs) {
    const p = ease((t - A.a.t0) / (A.a.t1 - A.a.t0));
    for (const m of [A.core.mesh, A.glow.mesh]) { const n = m.geometry.index.count; m.geometry.setDrawRange(0, Math.floor(n * p / 3) * 3); m.visible = p > 0; }
    A.head.visible = p > 0 && p < 1; if (A.head.visible) A.head.position.copy(A.core.curve.getPointAt(p));
  }
  for (const M of markers) {
    const k = ease((t - M.m.t0) / 0.6), pulse = 1 + 0.25 * Math.sin((t - M.m.t0) * 5);
    const on = k > 0 && (!M.m.t1 || t < M.m.t1);
    M.s.visible = M.beam.visible = on; M.s.scale.setScalar((M.m.size ?? 0.05) * k * pulse); M.beam.scale.set(1, Math.max(k, 0.001), 1);
  }
  renderer.render(scene, camera);
  return labels.map(L => { const p = L.v.clone().project(camera); return [L.id, Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), p.z < 1 ? 1 : 0]; });
};
window.ready = true;
