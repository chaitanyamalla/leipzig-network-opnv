// Meshopt-encode LoD2 tiles and store as base64 text (.b64) so they can be
// pushed through the GitHub snapshot tool and fetched lazily by the page.
import {readFileSync, writeFileSync, readdirSync, unlinkSync} from 'fs';
import {MeshoptEncoder} from '../data/meshopt-test/node_modules/meshoptimizer/index.js';
await MeshoptEncoder.ready;
const dir = new URL('../public/lod2/', import.meta.url).pathname;
let total = 0;
for (const fn of readdirSync(dir).filter(f => f.endsWith('.bin'))) {
  const d = readFileSync(dir + fn);
  const nv = d.readUInt32LE(4), ni = d.readUInt32LE(8);
  const verts = new Uint8Array(d.subarray(32, 32 + nv * 12));
  const idx = new Uint32Array(ni); for (let i=0;i<ni;i++) idx[i]=d.readUInt32LE(32+nv*12+i*4);
  const encV = MeshoptEncoder.encodeVertexBuffer(verts, nv, 12);
  const encI = MeshoptEncoder.encodeIndexBuffer(new Uint8Array(idx.buffer), ni, 4);
  const head = Buffer.alloc(40);
  d.copy(head, 0, 0, 32); head.write('L2M1', 0);
  head.writeUInt32LE(encV.length, 32); head.writeUInt32LE(encI.length, 36);
  const out = Buffer.concat([head, Buffer.from(encV), Buffer.from(encI)]);
  const b64 = out.toString('base64');
  writeFileSync(dir + fn.replace('.bin', '.b64'), b64);
  unlinkSync(dir + fn);
  total += b64.length;
  console.log(fn, 'raw', d.length, 'meshopt', out.length, 'b64', b64.length);
}
console.log('TOTAL b64 MB', (total / 1e6).toFixed(1));
