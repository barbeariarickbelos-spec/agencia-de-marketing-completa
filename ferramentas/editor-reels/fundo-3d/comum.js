// Peças comuns dos cenários (three r160). Cada cenário expõe window.quadro(t) e window.pronto.
import * as THREE from 'three';
import { EffectComposer } from './node_modules/three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from './node_modules/three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from './node_modules/three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from './node_modules/three/examples/jsm/postprocessing/OutputPass.js';
export const W = 720, H = 1280;
export const RED = 0xED2936, OFF = 0xF7F1EC, BLACK = 0x0D0D0D;
export function base(bloom = [0.9, 0.6, 0.15]) {
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setSize(W, H); r.setPixelRatio(1); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
  document.body.appendChild(r.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(BLACK);
  const cam = new THREE.PerspectiveCamera(42, W / H, 0.1, 200);
  const comp = new EffectComposer(r); comp.addPass(new RenderPass(scene, cam));
  comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), ...bloom)); comp.addPass(new OutputPass());
  return { THREE, r, scene, cam, comp };
}
