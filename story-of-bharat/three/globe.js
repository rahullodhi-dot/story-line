// Cinematic Earth globe for Story of Bharat. Driven frame-by-frame: window.setup(cfg) then window.renderAt(t).
import * as THREE from 'three';

const W = 1920, H = 1080;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, W / H, 0.01, 200);

const D2R = Math.PI / 180;
export function ll(lat, lon, r = 1) {
  const phi = (lon + 180) * D2R, th = (90 - lat) * D2R;
  return new THREE.Vector3(-Math.cos(phi) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(phi) * Math.sin(th) * r);
}
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };

// ---------------------------------------------------------------- shaders
const NOISE = `
float hash(vec3 p){ p = fract(p*0.3183099+.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vnoise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=0.5, s=0.0; for(int i=0;i<6;i++){ s+=a*vnoise(p); p*=2.03; a*=0.5; } return s; }`;

const earthMat = new THREE.ShaderMaterial({
  uniforms: {
    day: { value: null }, sunDir: { value: new THREE.Vector3(1, 0, 0) }, time: { value: 0 },
    clouds: { value: 0.75 }, ash: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] },
    ashA: { value: [0, 0, 0] }, tint: { value: new THREE.Vector3(1, 1, 1) }, night: { value: 0.0 },
  },
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    void main(){ vUv=uv; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz;
      gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: NOISE + `
    uniform sampler2D day; uniform vec3 sunDir; uniform float time; uniform float clouds;
    uniform vec4 ash[3]; uniform float ashA[3]; uniform vec3 tint; uniform float night;
    varying vec2 vUv; varying vec3 vN; varying vec3 vW;
    void main(){
      vec3 n=normalize(vN), v=normalize(cameraPosition-vW), p=normalize(vW);
      vec3 tex=texture2D(day,vUv).rgb;
      float ndl=dot(n,sunDir); float lit=smoothstep(-0.18,0.45,ndl);
      float ocean=smoothstep(0.02,0.12,tex.b-max(tex.r,tex.g)*0.92);
      vec3 col=pow(tex,vec3(1.12))*1.05; col=mix(col,col*vec3(0.85,0.95,1.15),ocean);
      col*=mix(0.05+0.05*night,1.2,lit);
      vec3 h=normalize(sunDir+v); float spec=pow(max(dot(n,h),0.0),60.0)*ocean*lit;
      col+=vec3(1.0,0.86,0.66)*spec*0.55;
      // clouds
      float c=fbm(p*5.5+vec3(time*0.012,0.0,time*0.006));
      c=smoothstep(0.56,0.74,c)*clouds;
      col=mix(col,vec3(0.97)*mix(0.04,1.05,lit),c*0.7);
      // volcanic ash
      for(int i=0;i<3;i++){ if(ashA[i]<=0.001) continue;
        float d=acos(clamp(dot(p,normalize(ash[i].xyz)),-1.0,1.0));
        float a=(1.0-smoothstep(ash[i].w*0.55,ash[i].w,d))*ashA[i]*(0.55+0.45*fbm(p*9.0+time*0.05));
        col=mix(col,vec3(0.30,0.27,0.24)*mix(0.18,0.9,lit),clamp(a*1.15,0.0,0.95)); }
      // atmosphere rim + twilight
      float fres=pow(1.0-max(dot(n,v),0.0),2.6);
      col+=vec3(0.32,0.58,1.0)*fres*(0.15+0.85*lit)*0.55;
      col+=vec3(1.0,0.45,0.18)*exp(-pow(ndl*7.0,2.0))*0.10;
      gl_FragColor=vec4(col*tint,1.0);
    }`,
});
const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 192, 128), earthMat);
scene.add(earth);

const glowMat = new THREE.ShaderMaterial({
  uniforms: { sunDir: earthMat.uniforms.sunDir },
  vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform vec3 sunDir; varying vec3 vN; varying vec3 vW;
    void main(){ vec3 v=normalize(cameraPosition-vW); float i=pow(max(0.0,0.72-dot(vN,v)),5.0)*4.0;
      float lit=0.25+0.75*smoothstep(-0.4,0.6,dot(normalize(vW),sunDir));
      gl_FragColor=vec4(vec3(0.30,0.55,1.0)*i*lit,1.0); }`,
  side: THREE.BackSide, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.035, 96, 64), glowMat));

// stars
{
  const g = new THREE.BufferGeometry(), N = 2600, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  let s = 12345; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) {
    const u = rnd() * 2 - 1, a = rnd() * Math.PI * 2, r = 60, k = Math.sqrt(1 - u * u);
    pos.set([Math.cos(a) * k * r, u * r, Math.sin(a) * k * r], i * 3);
    const b = 0.35 + 0.65 * rnd() ** 3; col.set([b, b, b * (0.9 + 0.2 * rnd())], i * 3);
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 0.12, vertexColors: true, sizeAttenuation: true })));
}

// ---------------------------------------------------------------- overlays
function glowTex(r, g, b) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, `rgba(255,255,255,1)`); gr.addColorStop(0.18, `rgba(${r},${g},${b},0.95)`);
  gr.addColorStop(0.5, `rgba(${r},${g},${b},0.25)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
function slerpPath(pts, n, height) {
  const out = []; const segs = pts.length - 1;
  for (let s = 0; s < segs; s++) {
    const a = ll(...pts[s]), b = ll(...pts[s + 1]); const ang = a.angleTo(b);
    for (let i = 0; i <= n; i++) {
      if (s > 0 && i === 0) continue;
      const u = i / n, sa = Math.sin(ang) || 1e-6;
      const v = a.clone().multiplyScalar(Math.sin((1 - u) * ang) / sa).add(b.clone().multiplyScalar(Math.sin(u * ang) / sa));
      const U = (s + u) / segs;
      out.push(v.normalize().multiplyScalar(1.004 + height * Math.sin(Math.PI * U)));
    }
  }
  return out;
}
let cfg = null, arcs = [], markers = [], labelVecs = [], camKeys = [];
const hex = c => new THREE.Color(c);

window.setup = async (c) => {
  cfg = c;
  const tex = await new THREE.TextureLoader().loadAsync('/assets/' + (c.texture || 'earth_day.jpg'));
  tex.anisotropy = 8; tex.colorSpace = THREE.NoColorSpace; earthMat.uniforms.day.value = tex;
  earthMat.uniforms.clouds.value = c.clouds ?? 0.75;
  for (const a of c.arcs || []) {
    const pts = slerpPath(a.path, 48, a.height ?? 0.06);
    const curve = new THREE.CatmullRomCurve3(pts);
    const mk = (w, op, add) => {
      const g = new THREE.TubeGeometry(curve, pts.length * 2, w, 10, false);
      const m = new THREE.MeshBasicMaterial({ color: hex(a.color || '#ff9a3c'), transparent: true, opacity: op,
        blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, depthWrite: false });
      const mesh = new THREE.Mesh(g, m); scene.add(mesh); return mesh;
    };
    const head = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(255, 170, 80), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    head.scale.setScalar(0.09); scene.add(head);
    arcs.push({ a, curve, core: mk(a.width ?? 0.0045, 1.0, false), glow: mk((a.width ?? 0.0045) * 3.2, 0.35, true), head });
  }
  for (const m of c.markers || []) {
    const rgb = hex(m.color || '#ff5a3c');
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(rgb.r * 255 | 0, rgb.g * 255 | 0, rgb.b * 255 | 0), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    s.position.copy(ll(m.lat, m.lon, 1.01)); scene.add(s); markers.push({ m, s });
  }
  labelVecs = (c.labels || []).map(l => ({ id: l.id, v: ll(l.lat, l.lon, 1.0) }));
  camKeys = c.camera;
  return renderer.getContext().getParameter(renderer.getContext().VERSION) + ' | ' + (renderer.getContext().getExtension('WEBGL_debug_renderer_info') ?
    renderer.getContext().getParameter(renderer.getContext().getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL) : '?');
};

function camAt(t) {
  let i = 0; while (i < camKeys.length - 2 && t > camKeys[i + 1].t) i++;
  const A = camKeys[i], B = camKeys[Math.min(i + 1, camKeys.length - 1)];
  const k = B.t > A.t ? ease((t - A.t) / (B.t - A.t)) : 0;
  let dl = B.lon - A.lon; if (dl > 180) dl -= 360; if (dl < -180) dl += 360;
  return { lat: A.lat + (B.lat - A.lat) * k, lon: A.lon + dl * k, dist: A.dist + (B.dist - A.dist) * k,
           shift: (A.shift ?? 0) + ((B.shift ?? 0) - (A.shift ?? 0)) * k, roll: (A.roll ?? 0) + ((B.roll ?? 0) - (A.roll ?? 0)) * k };
}

window.renderAt = (t) => {
  const c = camAt(t);
  camera.position.copy(ll(c.lat, c.lon, c.dist)); camera.up.set(0, 1, 0); camera.lookAt(0, 0, 0);
  camera.rotateZ(c.roll * D2R);
  if (c.shift) camera.setViewOffset(W, H, -c.shift, 0, W, H); else camera.clearViewOffset();
  camera.updateMatrixWorld();
  const cd = camera.position.clone().normalize(); const up = new THREE.Vector3(0, 1, 0);
  const left = new THREE.Vector3().crossVectors(cd, up).normalize();
  earthMat.uniforms.sunDir.value.copy(cd.clone().multiplyScalar(0.72).add(left.multiplyScalar(0.62)).add(up.multiplyScalar(0.3)).normalize());
  earthMat.uniforms.time.value = t;
  // arcs
  for (const A of arcs) {
    const p = ease((t - A.a.t0) / (A.a.t1 - A.a.t0)); const fade = A.a.fade ? 1 - ease((t - A.a.fade) / 0.8) : 1;
    for (const m of [A.core, A.glow]) {
      const total = m.geometry.index.count; m.geometry.setDrawRange(0, Math.floor(total * p / 3) * 3);
      m.material.opacity = (m === A.core ? 1 : 0.35) * fade; m.visible = p > 0;
    }
    A.head.visible = p > 0 && p < 1; if (A.head.visible) A.head.position.copy(A.curve.getPointAt(p));
  }
  for (const M of markers) {
    const k = ease((t - M.m.t0) / 0.5); const pulse = 1 + 0.25 * Math.sin((t - M.m.t0) * 5);
    M.s.visible = k > 0 && (!M.m.t1 || t < M.m.t1); M.s.scale.setScalar((M.m.size ?? 0.08) * k * pulse);
  }
  // ash
  const ash = cfg.ash || [];
  for (let i = 0; i < 3; i++) {
    const a = ash[i];
    if (!a) { earthMat.uniforms.ashA.value[i] = 0; continue; }
    const k = ease((t - a.t0) / (a.t1 - a.t0));
    const v = ll(a.lat, a.lon); earthMat.uniforms.ash.value[i].set(v.x, v.y, v.z, (a.r0 + (a.r1 - a.r0) * k) * D2R);
    earthMat.uniforms.ashA.value[i] = t < a.t0 ? 0 : (a.alpha ?? 0.85) * (a.out ? 1 - ease((t - a.out) / 1.5) : 1);
  }
  renderer.render(scene, camera);
  // label projection
  return labelVecs.map(L => {
    const p = L.v.clone(); const facing = p.clone().normalize().dot(camera.position.clone().sub(p).normalize());
    p.project(camera); return [L.id, Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), facing > 0.08 ? 1 : 0];
  });
};
window.ready = true;
