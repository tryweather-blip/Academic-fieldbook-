import {REFERENCE_HASHES} from './reference-integrity.js';
// Reference data is bundled, immutable, and separate from personal ministry data.
export const DATA_VERSION='2026-10-29.2';
export const REFERENCE_CACHE='fieldbook-reference-'+DATA_VERSION;
const pending=new Map();let catalog,referenceDB;
function db(){return referenceDB||=new Promise((resolve,reject)=>{const r=indexedDB.open('fieldbook-reference-v1',1);r.onupgradeneeded=()=>r.result.createObjectStore('files');r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
async function stored(path){const database=await db();return new Promise((resolve,reject)=>{const r=database.transaction('files').objectStore('files').get(DATA_VERSION+'/'+path);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
async function put(path,blob){const database=await db();return new Promise((resolve,reject)=>{const tx=database.transaction('files','readwrite');tx.objectStore('files').put(blob,DATA_VERSION+'/'+path);tx.oncomplete=()=>resolve();tx.onerror=()=>reject(tx.error)})}
const paths=Object.keys(REFERENCE_HASHES);
const totalBytes=Object.values(REFERENCE_HASHES).reduce((n,x)=>n+x.bytes,0);
if(paths.length!==415)throw Error('Incomplete biblical reference integrity table');
let referenceOperation=false;
async function matches(path,blob){
 const expected=REFERENCE_HASHES[path];
 if(!expected||!(blob instanceof Blob)||blob.size!==expected.bytes)return false;
 const digest=await globalThis.crypto.subtle.digest('SHA-256',await blob.arrayBuffer());
 return Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('')===expected.sha256;
}
async function invalidate(){await put('offline-ready',null)}
async function markReady(){await put('offline-ready',new Blob([JSON.stringify({version:DATA_VERSION,integrity:'sha256-v1',files:paths.length})]))}
async function download(path){
 if(!Object.hasOwn(REFERENCE_HASHES,path))throw Error('Unknown reference file: '+path);
 const r=await fetch(new URL('./bible-data/'+path,import.meta.url),{cache:'no-store'});
 if(!r.ok)throw Error('Download failed: '+path);
 const blob=await r.blob();
 if(!(await matches(path,blob)))throw Error('Downloaded reference failed SHA-256 verification: '+path);
 JSON.parse(await blob.text());await put(path,blob);return blob;
}
async function obtain(path){
 let blob=await stored(path);
 if(!(await matches(path,blob))){
  await invalidate();
  blob=await download(path);
 }
 return JSON.parse(await blob.text());
}
export async function data(path){if(!pending.has(path)){pending.set(path,obtain(path).catch(e=>{pending.delete(path);throw e}));const bookKeys=[...pending.keys()].filter(p=>p.startsWith('books/'));while(bookKeys.length>3)pending.delete(bookKeys.shift());const lexKeys=[...pending.keys()].filter(p=>p.startsWith('lex/'));while(lexKeys.length>24)pending.delete(lexKeys.shift())}return pending.get(path)}
export async function getCatalog(){catalog||=await data('catalog.json');return catalog}
export function validateRef(r){if(!catalog)throw Error('Bible catalog is still loading');const b=catalog.books[Number(r.book)];const c=Number(r.chapter),v=Number(r.verse),ec=Number(r.endChapter||c),ev=Number(r.endVerse||v);if(!b||![c,v,ec,ev].every(Number.isInteger)||c<1||ec<c||ec>b.verses.length||v<1||v>b.verses[c-1]||ev<1||ev>b.verses[ec-1]||(ec===c&&ev<v))throw Error('Choose a valid Bible chapter and verse range');return{book:b.id,chapter:c,verse:v,endChapter:ec,endVerse:ev}}
export function address(r){const b=catalog?.books[r.book];return `${b?.name||'Bible'} ${r.chapter}:${r.verse}${r.endChapter&&r.endChapter!==r.chapter?`–${r.endChapter}:${r.endVerse}`:r.endVerse&&r.endVerse!==r.verse?`–${r.endVerse}`:''}`}
export function parseReference(text){if(!catalog)return null;const m=String(text).trim().match(/^([1-3]?\s*[A-Za-z ]+?)\.?\s+(\d+):(\d+)(?:\s*[–—-]\s*(?:(\d+):)?(\d+))?$/);if(!m)return null;const name=m[1].toLowerCase().replace(/[ .]/g,'');let books=catalog.books.filter(b=>[b.name,b.code,...b.aliases,...(b.name==='Psalms'?['Psalm']:[])].some(n=>n.toLowerCase().replace(/[ .]/g,'')===name));if(books.length!==1)return null;try{return validateRef({book:books[0].id,chapter:+m[2],verse:+m[3],endChapter:+m[4]||+m[2],endVerse:+m[5]||+m[3]})}catch{return null}}
export async function passage(r){r=validateRef(r);const chapters=await data(`books/${r.book}.json`);let lines=[];for(let c=r.chapter;c<=r.endChapter;c++)for(const v of chapters[c-1])if((c!==r.chapter||v.v>=r.verse)&&(c!==r.endChapter||v.v<=r.endVerse))lines.push(`${r.chapter===r.endChapter?v.v:c+':'+v.v} ${v.t.map(t=>t[0]).join('')}`);return lines.join('\n\n')}
export function lexicalBucket(id){if(!/^[GH][1-9]\d*$/.test(id))throw Error('Enter a Strong’s number such as G4151 or H7307');return id[0]+Math.floor(Number(id.slice(1))/100)}
export async function lexical(id){if(id.startsWith('BDB:'))return(await data('bdb.json'))[id.slice(4)];return(await data('lex/'+lexicalBucket(id)+'.json'))[id]}
export async function concordance(id){if(!/^[GH][1-9]\d*$/.test(id))return[];try{return(await data('concordance/'+lexicalBucket(id)+'.json'))[id]||[]}catch{return[]}}
export async function offlineState(){
 try{
  const marker=await stored('offline-ready');
  const m=marker?JSON.parse(await marker.text()):null;
  const ready=m?.version===DATA_VERSION&&m?.integrity==='sha256-v1'&&m?.files===paths.length;
  return {ready,message:ready?'Complete Bible and lexical assets saved offline. Last full SHA-256 verification passed.':'Complete offline preparation or verification has not finished.'};
 }catch(e){return {ready:false,message:'Reference storage unavailable: '+e.message}}
}
// The integrity table is a static, precached module derived from the verified release archive.
// Both preparation and verification check the manifest itself and every reference asset.
async function scan(repair,progress){
 if(referenceOperation)throw Error('Another reference operation is running');
 referenceOperation=true;let next=0,done=0,repaired=0;const bad=[];
 try{
  await invalidate();pending.clear();catalog=undefined;
  const workers=Array.from({length:4},async()=>{
   while(next<paths.length){
    const path=paths[next++];
    if(!(await matches(path,await stored(path)))){
     if(repair){await download(path);repaired++}
     else bad.push(path);
    }
    done++;progress?.(done,paths.length,totalBytes);
   }
  });
  const results=await Promise.allSettled(workers),failure=results.find(r=>r.status==='rejected');
  if(failure)throw failure.reason;
  if(bad.length)throw Error('Offline verification failed: '+bad.length+' missing or damaged file(s). '+bad.slice(0,5).join(', ')+'. Reconnect and select Prepare complete Bible for offline to repair only those files.');
  if(done!==paths.length)throw Error('Incomplete reference verification: '+done+' / '+paths.length);
  await markReady();return {checked:done,repaired};
 }finally{referenceOperation=false}
}
export async function prepareOffline(progress){
 const result=await scan(true,progress);
 const assets=await data('assets.json');
 return {...assets,...result};
}
export async function verifyOffline(progress){
 const result=await scan(false,progress);
 return 'Passed: all '+result.checked+' reference files verified by SHA-256 directly from local storage; no reference-network requests.';
}
