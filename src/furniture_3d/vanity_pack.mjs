import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {weld,meshopt,quantize} from '@gltf-transform/functions';import {MeshoptEncoder} from 'meshoptimizer';
await MeshoptEncoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
const d=await io.read(process.argv[2]);
for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){const n=p.getMaterial().getName().slice(2);
 if(['floor','shell','things','case','inside','move','mirror','back','strip','button'].includes(n))p.setAttribute('NORMAL',null);
 if(['gold','steel','mirror','back','strip','button'].includes(n)){p.setAttribute('TEXCOORD_0',null);p.setAttribute('TEXCOORD_1',null)}}
// the packing moves a node's zero point: every part keeps its own (a door turns about it) in a parent
for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m)continue;const c=d.createNode('').setMesh(m);n.setMesh(null);n.addChild(c)}
await d.transform(weld(),meshopt({encoder:MeshoptEncoder,level:'high',quantizePosition:15,quantizeTexcoord:14,quantizeNormal:10}));
await io.write(process.argv[3],d);
for(const n of d.getRoot().listNodes())console.log(n.getName(),n.getMesh()?.listPrimitives().map(p=>p.getMaterial().getName()+':'+p.listSemantics()).join(' '));
