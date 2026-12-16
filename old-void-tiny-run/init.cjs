const fs=require('fs'),p=require('path'),c=require('crypto');
const dst=process.argv[2];
if(!dst)throw Error('usage: node init.cjs NEW_DIRECTORY [--smoke]');
fs.mkdirSync(dst);
const hashes={};
const layout=[
['encoder.0.weight',800,50],['encoder.0.bias',16,50],
['encoder.2.weight',3456,144],['encoder.2.bias',24,144],
['encoder.4.weight',6912,216],['encoder.4.bias',32,216],
['encoder.7.weight',16384,512],['encoder.7.bias',32,512],
['projector.0.weight',32,0,1],['projector.0.bias',32,0,0],
['projector.1.weight',1536,32],['projector.1.bias',48,32],
['projector.3.weight',768,48],['projector.3.bias',16,48],
['predictor.0.weight',768,16],['predictor.0.bias',48,16],
['predictor.2.weight',768,48],['predictor.2.bias',16,48]];
const parameters=layout.reduce((n,row)=>n+row[1],0);
for(const seed of (process.argv[3]==='--smoke'?[0]:[0,42,3072,101,223,509,719,1009,2027,4093])){
 let s=seed+123456789, off=0, b=Buffer.alloc(4*parameters);
 for(const [name,n,fan,v] of layout)
   for(let i=0;i<n;i++) {
    s^=s<<13; s^=s>>>17; s^=s<<5;
    b.writeFloatLE(fan?(((s>>>0)/4294967296)*2-1)/Math.sqrt(fan):v, off); off+=4;
   }
 fs.writeFileSync(p.join(dst,'seed_'+seed+'.f32'),b,{flag:'wx'});
 hashes[seed]=c.createHash('sha256').update(b).digest('hex');
}
fs.writeFileSync(p.join(dst,'manifest.json'),JSON.stringify({format:'f32le-v1',layout,parameters,hashes,node:process.version,platform:process.platform,architecture:process.arch},null,2),{flag:'wx'});