import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
fs.mkdirSync('parts',{recursive:true})
let table={}
for(const sex of ['male','female']){
 const doc=await io.read('anatomy-'+sex+'.glb')
 for(const node of doc.getRoot().listNodes()){
 if(!node.getMesh()) continue;
 if(sex=='female'&&!/uter|ovar|fallop|reprod|vagin/.test(node.getName()))continue;
 const name=(sex=='female'?'f_':'')+node.getName()
 const p=node.getMesh().listPrimitives()[0],v=p.getAttribute('POSITION'),normal=p.getAttribute('NORMAL'),M=node.getWorldMatrix(),ind=p.getIndices().getArray()
 const a=new Float32Array(v.getCount()*6)
 for(let i=0;i<v.getCount();i++){
 const [x,y,z]=v.getElement(i,[]);for(let j=0;j<3;j++)a[6*i+j]=M[j]*x+M[4+j]*y+M[8+j]*z+M[12+j]
 a.set(normal.getElement(i,[]),6*i+3)
 }
 table[name]=[node.getParentNode()?.getName(),v.getCount(),Math.floor(ind.length/3)]
 fs.writeFileSync('parts/'+name+'.bin',Buffer.concat([Buffer.from(a.buffer),Buffer.from(new Uint32Array(ind).buffer)]))
 }
}
fs.writeFileSync('parts/index.json',JSON.stringify(table))
